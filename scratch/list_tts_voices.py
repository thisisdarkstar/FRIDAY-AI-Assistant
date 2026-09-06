import asyncio
import edge_tts

async def main():
    voices = await edge_tts.list_voices()
    en_voices = [v for v in voices if v["Locale"].startswith("en-")]
    print(f"Total English voices in Edge-TTS: {len(en_voices)}\n")
    for v in sorted(en_voices, key=lambda x: x["Locale"]):
        print(f"{v['ShortName']:<30} | {v['Gender']:<6} | {v['Locale']:<7} | {v.get('FriendlyName', '')}")

if __name__ == "__main__":
    asyncio.run(main())
