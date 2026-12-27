# olbrzym: głowa → ciało (ok. 1,5 min)
cd ~/stadt-cloud; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; H="C:/Users/dimau/blender-assets/human/x/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend"
"$B" -b "$H" -P tools/blender/riese2.py -- export > out/r2.log 2>&1; grep -E "^(LOKI|popier|MODELL)|Error|line [0-9]+, in <mod" out/r2.log | grep -v "gql\|login_man" | cut -c1-300
"$B" -b "$H" -P tools/blender/riese_koerper.py -- $1 > out/rk.log 2>&1; grep -E "^(MODELL|BILD)|Error|riese_koerper.py" out/rk.log | grep -v gql | cut -c1-250
"$B" -b --factory-startup -P tools/blender/pruef13.py 2>&1 | grep -E "DZIURY|Error"  # B-78: ma być 0
