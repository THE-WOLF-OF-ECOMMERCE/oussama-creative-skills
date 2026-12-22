# Where these sounds come from

`click.wav` and `whoosh.wav` are original: made on 2026-12-22 with ffmpeg (9.0.2) from math formulas and generated
noise, with no recording or third-party sound in them. They are part of the pack and covered by its LICENSE.
remix.py mixes the whoosh under the A → B dissolve (at 0.35×) and the click under the order pill (at 0.6×).

These commands rebuild them byte for byte:

```
ffmpeg -v error -y -f lavfi -i "aevalsrc='0.9*sin(2*PI*1800*t)*exp(-t*60)+0.35*(random(0)*2-1)*exp(-t*500)':s=44100:d=0.05" -af "highpass=f=500,volume=-24dB:precision=double,afade=t=out:st=0.04:d=0.01" -ac 1 -c:a pcm_s16le -fflags +bitexact -flags:a +bitexact -map_metadata -1 click.wav
ffmpeg -v error -y -f lavfi -i "aevalsrc='(random(0)*2-1)*pow(sin(PI*t/0.6),2)*(0.6+0.4*sin(PI*t/0.6))':s=48000:d=0.6" -af "highpass=f=350,lowpass=f=3200,volume=-7.5dB:precision=double" -ac 1 -c:a pcm_s16le -fflags +bitexact -flags:a +bitexact -map_metadata -1 whoosh.wav
```

- click.wav: 0.05 s, 44.1 kHz mono, peak −23.3 dB: a 1.8 kHz tone with a fast decay and a short noise transient.
- whoosh.wav: 0.6 s, 48 kHz mono, peak −10.9 dB: band-passed noise (350 Hz to 3.2 kHz) that swells and fades.
