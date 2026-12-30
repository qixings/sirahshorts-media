#!/bin/bash
# vo.mp3 -> audio/voice.m4a + audio/timing.json, trimming eleven_v3's long inner pauses. Run inside the episode folder.
set -e
T=../../engine/tools
mkdir -p audio/takes out
echo '{"cut_before": {"2": 7.8, "3": 13.9, "4": 20.7, "5": 30.1, "6": 39.45, "7": 49.5, "8": 55.95, "9": 63.8, "10": 72.5}}' > audio/overrides.json
ffmpeg -v error -y -i vo.mp3 -ar 48000 audio/takes/T01_all.wav
python3 $T/split_takes.py --project .
for f in audio/lines/seg*.wav; do
  ffmpeg -v error -y -i $f -af "silenceremove=stop_periods=-1:stop_duration=0.34:stop_silence=0.34:stop_threshold=-42dB" -ar 48000 -ac 1 audio/tmp.wav
  mv audio/tmp.wav $f
done
python3 $T/build_narration.py --project . --lead 0.4 --tail 1.8 --target 64.5
ffmpeg -v error -y -i audio/narration.m4a -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 audio/voice.m4a
