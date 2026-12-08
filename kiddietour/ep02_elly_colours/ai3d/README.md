# Elly Episode 2 – AI 3D version (prompt pack + assembler)

Reference video jaisa Pixar-style 3D look AI image-to-video tools se banta hai (Kling, Google Veo, Hailuo/MiniMax, Runway, Pika). Ye folder unke liye poora kit hai.

## Steps

1. **Prompts:** [`PROMPTS.md`](PROMPTS.md) kholo. Isme 42 shots hain, har shot ka ready prompt, camera aur Elly ki dialogue. Spreadsheet chahiye to [`shots.csv`](shots.csv) use karo.
2. **Clips banao:** har shot ke liye AI tool me **Elly ki reference image attach karo**, prompt paste karo, negative prompt daalo aur 16:9 me 5 ya 10 second ka clip banao.
3. **Lip-sync (optional):** jis shot me Elly bolti hai, `audio/shot_XX.wav` tool ke lip-sync feature me upload karo.
4. **Save:** clips ko `clips/shot_01.mp4`, `clips/shot_02.mp4` … naam se is folder me rakho.
5. **Jodo:**
   ```bash
   python3 ../audio.py         # agar ../build/ nahi hai (voice, music, timeline)
   python3 shots.py assemble   # -> ../output/KiddieTour_Ep02_AI3D.mp4
   ```

**Assembler kya karta hai:**
- har clip ko 1920×1080, 30 fps pe set karke shot ki length ke hisaab se trim karta hai
- episode ka voice, music aur SFX lagata hai
- RED, YELLOW jaise colour words on-screen add karta hai (AI tools text theek se nahi banate)
- English subtitles jodta hai

Jo shots abhi nahi bane, unki jagah 2.5D episode ka wahi hissa lag jata hai, isliye aap ek-ek shot banate hue kabhi bhi poora video dekh sakte ho.

## Tips for keeping Elly the same in every shot

- Har shot me wahi Elly reference image use karo. Kling me "Elements" / character reference, aur Veo / Hailuo me "subject reference" sabse achha kaam karta hai.
- Ek shot me ek hi action rakho. Lambe actions pehle se hi alag shots me baante gaye hain.
- Agar cap ya colour badal jaye, to wahi prompt dobara generate karo (seed badal ke). Prompt badalne ki zaroorat nahi.
