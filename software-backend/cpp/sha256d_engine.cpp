// SAVRAN software backend: native SHA-256 / SHA-256d engine.
// Two implementations of the same compression: portable scalar, and x86 SHA-NI.
// Both must match the Python golden model bit for bit (see software-backend/test_engine.py).
//
// Commands:
//   sha256d_engine compress <impl>                 stdin lines "state(64 hex) block(128 hex)" -> digest hex
//   sha256d_engine scan <header160hex> <start> <count> <impl> <threads>   -> valid nonces
//   sha256d_engine bench <seconds> <threads> <impl>                       -> hashes/s (benchmark only)
// impl = scalar | shani
//
// Benchmarks hash a fixed test header; this program does not connect to any pool.

#include <algorithm>
#include <atomic>
#include <climits>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

#if defined(__x86_64__) && defined(__SHA__)
#include <immintrin.h>
#define SAVRAN_HAVE_SHANI 1
#endif

namespace {

const uint32_t K[64] = {
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2};

const uint32_t H0[8] = {0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
                        0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19};

inline uint32_t rotr(uint32_t x, int n) { return (x >> n) | (x << (32 - n)); }
inline uint32_t be32(const uint8_t* p) {
    return (uint32_t(p[0]) << 24) | (uint32_t(p[1]) << 16) | (uint32_t(p[2]) << 8) | p[3];
}
inline uint32_t bswap(uint32_t x) { return __builtin_bswap32(x); }

// ---------------------------------------------------------------- scalar
// state: 8 words, w16: 16 message words (already big-endian decoded).
void compress_scalar(uint32_t state[8], const uint32_t w16[16]) {
    uint32_t w[64];
    std::memcpy(w, w16, 64);
    for (int t = 16; t < 64; ++t) {
        uint32_t s0 = rotr(w[t - 15], 7) ^ rotr(w[t - 15], 18) ^ (w[t - 15] >> 3);
        uint32_t s1 = rotr(w[t - 2], 17) ^ rotr(w[t - 2], 19) ^ (w[t - 2] >> 10);
        w[t] = w[t - 16] + s0 + w[t - 7] + s1;
    }
    uint32_t a = state[0], b = state[1], c = state[2], d = state[3];
    uint32_t e = state[4], f = state[5], g = state[6], h = state[7];
    for (int t = 0; t < 64; ++t) {
        uint32_t t1 = h + (rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)) + ((e & f) ^ (~e & g)) + K[t] + w[t];
        uint32_t t2 = (rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)) + ((a & b) ^ (a & c) ^ (b & c));
        h = g; g = f; f = e; e = d + t1; d = c; c = b; b = a; a = t1 + t2;
    }
    state[0] += a; state[1] += b; state[2] += c; state[3] += d;
    state[4] += e; state[5] += f; state[6] += g; state[7] += h;
}

// ---------------------------------------------------------------- SHA-NI
#ifdef SAVRAN_HAVE_SHANI
void compress_shani(uint32_t state[8], const uint32_t w16[16]) {
    __m128i tmp = _mm_loadu_si128(reinterpret_cast<const __m128i*>(&state[0]));
    __m128i st1 = _mm_loadu_si128(reinterpret_cast<const __m128i*>(&state[4]));
    tmp = _mm_shuffle_epi32(tmp, 0xB1);            // CDAB
    st1 = _mm_shuffle_epi32(st1, 0x1B);            // EFGH
    __m128i st0 = _mm_alignr_epi8(tmp, st1, 8);    // ABEF
    st1 = _mm_blend_epi16(st1, tmp, 0xF0);         // CDGH
    const __m128i abef_save = st0, cdgh_save = st1;

    __m128i m[4];
    for (int i = 0; i < 4; ++i) m[i] = _mm_loadu_si128(reinterpret_cast<const __m128i*>(&w16[4 * i]));

    for (int g = 0; g < 16; ++g) {
        if (g >= 4) {
            // W group g = msg2(msg1(W[g-4], W[g-3]) + alignr(W[g-1], W[g-2], 4), W[g-1])
            __m128i x = _mm_sha256msg1_epu32(m[g & 3], m[(g - 3) & 3]);
            x = _mm_add_epi32(x, _mm_alignr_epi8(m[(g - 1) & 3], m[(g - 2) & 3], 4));
            m[g & 3] = _mm_sha256msg2_epu32(x, m[(g - 1) & 3]);
        }
        __m128i msg = _mm_add_epi32(m[g & 3], _mm_loadu_si128(reinterpret_cast<const __m128i*>(&K[4 * g])));
        st1 = _mm_sha256rnds2_epu32(st1, st0, msg);
        msg = _mm_shuffle_epi32(msg, 0x0E);
        st0 = _mm_sha256rnds2_epu32(st0, st1, msg);
    }
    st0 = _mm_add_epi32(st0, abef_save);
    st1 = _mm_add_epi32(st1, cdgh_save);
    tmp = _mm_shuffle_epi32(st0, 0x1B);            // FEBA
    st1 = _mm_shuffle_epi32(st1, 0xB1);            // DCHG
    st0 = _mm_blend_epi16(tmp, st1, 0xF0);         // DCBA
    st1 = _mm_alignr_epi8(st1, tmp, 8);            // HGFE
    _mm_storeu_si128(reinterpret_cast<__m128i*>(&state[0]), st0);
    _mm_storeu_si128(reinterpret_cast<__m128i*>(&state[4]), st1);
}
#endif

using CompressFn = void (*)(uint32_t*, const uint32_t*);

CompressFn pick(const std::string& impl) {
    if (impl == "scalar") return compress_scalar;
#ifdef SAVRAN_HAVE_SHANI
    if (impl == "shani") return compress_shani;
#endif
    std::fprintf(stderr, "implementation not available: %s\n", impl.c_str());
    std::exit(2);
}

std::vector<uint8_t> from_hex(const std::string& s) {
    std::vector<uint8_t> out(s.size() / 2);
    for (size_t i = 0; i < out.size(); ++i) out[i] = uint8_t(std::stoul(s.substr(2 * i, 2), nullptr, 16));
    return out;
}

// ---------------------------------------------------------------- SHA-256d mining kernel
struct Job {
    uint32_t mid[8];      // state after header[0:64]
    uint32_t tail[3];     // header[64:76] as big-endian words
    uint32_t target[8];   // 256-bit target, target[0] = most significant word
};

Job make_job(const std::vector<uint8_t>& header) {
    Job j;
    uint32_t w[16];
    for (int i = 0; i < 16; ++i) w[i] = be32(&header[4 * i]);
    std::memcpy(j.mid, H0, 32);
    compress_scalar(j.mid, w);
    for (int i = 0; i < 3; ++i) j.tail[i] = be32(&header[64 + 4 * i]);
    uint32_t bits = uint32_t(header[72]) | (uint32_t(header[73]) << 8) | (uint32_t(header[74]) << 16) |
                    (uint32_t(header[75]) << 24);
    uint8_t t[32] = {0};  // big-endian target bytes
    int exp = bits >> 24;
    uint32_t mant = bits & 0x007fffff;
    for (int i = 0; i < 3; ++i) {
        int pos = 32 - exp + i;
        if (pos >= 0 && pos < 32) t[pos] = uint8_t(mant >> (8 * (2 - i)));
    }
    for (int i = 0; i < 8; ++i) j.target[i] = be32(&t[4 * i]);
    return j;
}

// Returns true if SHA-256d(header with nonce) <= target. Uses the ADR-007 filter on H7 first.
inline bool try_nonce(const Job& j, uint32_t nonce, CompressFn fn, bool early_reject_ok) {
    uint32_t w[16] = {j.tail[0], j.tail[1], j.tail[2], bswap(nonce), 0x80000000u, 0, 0, 0,
                      0, 0, 0, 0, 0, 0, 0, 640};
    uint32_t s[8];
    std::memcpy(s, j.mid, 32);
    fn(s, w);
    uint32_t w2[16] = {s[0], s[1], s[2], s[3], s[4], s[5], s[6], s[7],
                       0x80000000u, 0, 0, 0, 0, 0, 0, 256};
    uint32_t h[8];
    std::memcpy(h, H0, 32);
    fn(h, w2);
    if (early_reject_ok && h[7] != 0) return false;   // necessary condition only (ADR-007)
    // Full 256-bit compare. hash_int is the digest read little-endian:
    // its most significant word is bswap(h[7]), then bswap(h[6]) ... bswap(h[0]).
    for (int i = 0; i < 8; ++i) {
        uint32_t hw = bswap(h[7 - i]);
        if (hw < j.target[i]) return true;
        if (hw > j.target[i]) return false;
    }
    return true;  // equal is valid (hash <= target)
}

bool target_allows_early_reject(const Job& j) { return j.target[0] == 0; }  // target < 2^224

}  // namespace

int main(int argc, char** argv) {
    if (argc < 2) {
        std::fprintf(stderr, "usage: see header comment\n");
        return 2;
    }
    std::string cmd = argv[1];

    if (cmd == "compress" && argc >= 3) {
        CompressFn fn = pick(argv[2]);
        std::string st, blk;
        while (std::cin >> st >> blk) {
            auto sb = from_hex(st), bb = from_hex(blk);
            uint32_t s[8], w[16];
            for (int i = 0; i < 8; ++i) s[i] = be32(&sb[4 * i]);
            for (int i = 0; i < 16; ++i) w[i] = be32(&bb[4 * i]);
            fn(s, w);
            for (int i = 0; i < 8; ++i) std::printf("%08x", s[i]);
            std::printf("\n");
        }
        return 0;
    }

    if (cmd == "scan" && argc >= 7) {
        auto header = from_hex(argv[2]);
        uint64_t start = std::stoull(argv[3]), count = std::stoull(argv[4]);
        CompressFn fn = pick(argv[5]);
        int threads = std::atoi(argv[6]);
        Job j = make_job(header);
        // Optional: explicit share target (64 hex, big-endian) and a hit limit.
        if (argc >= 8 && std::string(argv[7]) != "bits") {
            auto tb = from_hex(argv[7]);
            for (int i = 0; i < 8; ++i) j.target[i] = be32(&tb[4 * i]);
        }
        size_t max_hits = argc >= 9 ? std::stoul(argv[8]) : SIZE_MAX;
        std::atomic<bool> enough{false};
        bool er = target_allows_early_reject(j);
        std::vector<uint32_t> hits;
        std::mutex mu;
        std::vector<std::thread> pool;
        for (int t = 0; t < threads; ++t) {
            pool.emplace_back([&, t] {
                for (uint64_t n = start + t; n < start + count && !enough.load(std::memory_order_relaxed);
                     n += threads) {
                    if (try_nonce(j, uint32_t(n), fn, er)) {
                        std::lock_guard<std::mutex> lk(mu);
                        hits.push_back(uint32_t(n));
                        if (hits.size() >= max_hits) enough = true;
                    }
                }
            });
        }
        for (auto& th : pool) th.join();
        std::sort(hits.begin(), hits.end());
        if (hits.size() > max_hits) hits.resize(max_hits);
        for (uint32_t n : hits) std::printf("%u\n", n);
        return 0;
    }

    if (cmd == "bench" && argc >= 5) {
        double seconds = std::atof(argv[2]);
        int threads = std::atoi(argv[3]);
        CompressFn fn = pick(argv[4]);
        // Fixed test header (genesis block fields) so the benchmark is reproducible.
        auto header = from_hex(
            "0100000000000000000000000000000000000000000000000000000000000000000000003ba3edfd7a7b12b27ac72c3e"
            "67768f617fc81bc3888a51323a9fb8aa4b1e5e4a29ab5f49ffff001d1dac2b7c");
        Job j = make_job(header);
        std::atomic<bool> stop{false};
        std::atomic<uint64_t> total{0};
        std::vector<std::thread> pool;
        auto t0 = std::chrono::steady_clock::now();
        for (int t = 0; t < threads; ++t) {
            pool.emplace_back([&, t] {
                uint64_t n = uint64_t(t) << 32, local = 0;
                volatile bool sink = false;
                while (!stop.load(std::memory_order_relaxed)) {
                    for (int k = 0; k < 4096; ++k) sink = sink ^ try_nonce(j, uint32_t(n++), fn, true);
                    local += 4096;
                }
                total += local;
            });
        }
        std::this_thread::sleep_for(std::chrono::duration<double>(seconds));
        stop = true;
        for (auto& th : pool) th.join();
        double dt = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        std::printf("{\"impl\":\"%s\",\"threads\":%d,\"seconds\":%.3f,\"hashes\":%llu,\"hashes_per_s\":%.0f}\n",
                    argv[4], threads, dt, (unsigned long long)total.load(), total.load() / dt);
        return 0;
    }

    std::fprintf(stderr, "bad command\n");
    return 2;
}
