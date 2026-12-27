#!/bin/bash
# vo.mp3 -> audio/voice.m4a + audio/timing.json, trimming eleven_v3's long inner pauses. Run inside the episode folder.
set -e
T=../../engine/tools
mkdir -p audio/takes out
echo '{"cut_before": {"2": 11.45, "3": 22.78, "4": 28.15, "5": 34.2, "6": 38.8, "7": 47.25, "8": 58.45, "9": 69.5, "10": 80.95}}' > audio/overrides.json
ffmpeg -v error -y -i vo.mp3 -ar 48000 audio/takes/T01_all.wav
python3 $T/split_takes.py --project .
for f in audio/lines/seg*.wav; do
  ffmpeg -v error -y -i $f -af "silenceremove=stop_periods=-1:stop_duration=0.24:stop_silence=0.24:stop_threshold=-42dB" -ar 48000 -ac 1 audio/tmp.wav
  mv audio/tmp.wav $f
done
python3 $T/build_narration.py --project . --lead 0.4 --tail 1.8 --target 62
ffmpeg -v error -y -i audio/narration.m4a -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 audio/voice.m4a
