#!/data/data/com.termux/files/usr/bin/bash
# 10/11: prueba MNN SD1.5 (OpenCL vs CPU). Uso: bash img.sh <backend 3|0> <latente 32|64> <salida>
B=$1; L=$2; OUT=$3
D=~/waix/work/proyecto_generador_medios/mnn; M=~/waix/modelos/imagen/sd15_mnn
cd $D
P="flat vector cartoon vignette, friendly round guild mascot ant holding a tiny glowing seed, bright pastel colors, thick outlines, simple background, BioGuilds style"
export LD_LIBRARY_PATH=$D:/vendor/lib64:$PREFIX/lib SD_LATENT=$L
t0=$(date +%s.%N)
/data/data/com.termux/files/usr/bin/time -v ./diffusion_demo $M 0 0 $B 10 42 "$OUT" "$P" > "$OUT.log" 2>&1
rc=$?
t1=$(date +%s.%N)
echo "rc=$rc seg=$(echo "$t1 - $t0" | bc) maxrss_kb=$(grep 'Maximum resident' "$OUT.log" | awk '{print $NF}')" | tee -a "$OUT.log"
