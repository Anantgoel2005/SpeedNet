@echo off
echo 🚀 Launching 20 SpeedNet Nodes (Minimized)...

:: The /min flag keeps them minimized so they don't block your screen
start /min "Node 01" python node_sim.py Node_01
start /min "Node 02" python node_sim.py Node_02
start /min "Node 03" python node_sim.py Node_03
start /min "Node 04" python node_sim.py Node_04
start /min "Node 05" python node_sim.py Node_05
start /min "Node 06" python node_sim.py Node_06
start /min "Node 07" python node_sim.py Node_07
start /min "Node 08" python node_sim.py Node_08
start /min "Node 09" python node_sim.py Node_09
start /min "Node 10" python node_sim.py Node_10
start /min "Node 11" python node_sim.py Node_11
start /min "Node 12" python node_sim.py Node_12
start /min "Node 13" python node_sim.py Node_13
start /min "Node 14" python node_sim.py Node_14
start /min "Node 15" python node_sim.py Node_15
start /min "Node 16" python node_sim.py Node_16
start /min "Node 17" python node_sim.py Node_17
start /min "Node 18" python node_sim.py Node_18
start /min "Node 19" python node_sim.py Node_19
start /min "Node 20" python node_sim.py Node_20

echo ✅ All 20 nodes are running in the background!
pause