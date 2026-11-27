cd /OpenROAD-flow-scripts/flow
for d in pc base; do
  timeout 5400 make DESIGN_CONFIG=/work/src/slice_$d/config.mk WORK_HOME=/work/run_$d > /work/run_$d.log 2>&1
  echo "$d exit $?" >> /work/status.txt
done
