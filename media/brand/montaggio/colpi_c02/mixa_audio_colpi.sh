set -e
cd /home/claude/c02/v4
S="0 2.011 11.272 18.013 24.074 26.615"; TOT=30.315
i=0; inputs=""; filt=""; labs=""
for s in $S; do i=$((i+1)); n=$(printf "%02d" $i); ms=$(python3 -c "print(int($s*1000))")
 inputs="$inputs -i F$n.wav"
 if [ $i -eq 1 ]; then pre="atrim=start=0.25,asetpts=PTS-STARTPTS,"; else pre=""; fi
 filt="$filt[$((i-1)):a]${pre}aresample=48000,adelay=${ms}|${ms}[v$i];"; labs="$labs[v$i]"; done
ffmpeg -y -loglevel error $inputs -filter_complex "${filt}${labs}amix=inputs=6:normalize=0,apad,atrim=0:$TOT,loudnorm=I=-16:TP=-2:LRA=11[v]" -map "[v]" -ac 2 -ar 48000 voce.wav
# musica: bassa, sale da "La paura è un'ombra" fino a CORAGGIO, tace sulla domanda, torna su VITAFORTE
VOL="if(lt(t,18.0),0.16*min(t/0.3,1),if(lt(t,25.9),0.16+0.10*(t-18.0)/7.9,if(lt(t,26.5),0.26*(26.5-t)/0.6,if(lt(t,29.3),0,if(lt(t,29.9),0.25*min((t-29.3)/0.3,1),0.25*max((30.315-t)/0.415,0))))))"
ffmpeg -y -loglevel error -i musica.mp3 -filter_complex "[0:a]atrim=0:$TOT,aresample=48000,loudnorm=I=-16:TP=-2,volume='$VOL':eval=frame[m]" -map "[m]" -ac 2 musica.wav
ffmpeg -y -loglevel error -i voce.wav -i musica.wav -filter_complex "[0:a][1:a]amix=inputs=2:normalize=0,alimiter=limit=0.89[a]" -map "[a]" -ar 48000 mix.wav
ffmpeg -y -loglevel error -i video_muto.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart 2026-11_C02_ansia-coraggio.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 2026-11_C02_ansia-coraggio.mp4
