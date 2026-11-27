cd /OpenROAD-flow-scripts/flow
timeout 5400 make DESIGN_CONFIG=/work/src/slice_pc16/config.mk WORK_HOME=/work/run_pc16 > /work/run_pc16.log 2>&1
echo "pc16 exit $?" >> /work/status.txt
