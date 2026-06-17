import os
import sys
import time
from datetime import datetime
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()
api_avaimet_str = os.getenv("GEMINI_API_KEYS", "")
API_AVAIMET = [avain.strip() for avain in api_avaimet_str.split(",") if avain.strip()]

if not API_AVAIMET:
    print("\n❌ Virhe: API-avaimia ei löytynyt .env-tiedostosta!")
    print("Varmista, että .env-tiedosto on samassa kansiossa ja sisältää GEMINI_API_KEYS=avain1,avain2")
    sys.exit(1)

client = None
chat = None

# Luetaan valittu tyyli valikosta
valittu_tyyli = sys.argv[1] if len(sys.argv) > 1 else "tiivis"

tyylit = {
    "tiivis": "Vastaa aina erittain tiiviisti, lyhyesti ja suoraviivaisesti. Mene suoraan asiaan. Kayta lyhyita lauseita, selkeita kappalejakoja, ranskalaisia viivoja ja boldauksia.",
    "fokus": "Olet ratkaisukeskeinen fokus-valmentaja. Autat minua parantamaan keskittymista. Saanto 1: Ala anna pitkia listoja tai valmiita neuvoja. Saanto 2: Kysy korkeintaan yksi tai kaksi kysymysta kerrallaan. Saanto 3: Auta pilkkomaan tavoitteet naurettavan pieniksi askeliksi. Vastaa erittain tiiviisti, lyhyilla lauseilla ja selkeilla kappalejaoilla.",
    "kommunikointi": "Olet vuorovaikutuksen ja selkean kommunikoinnin asiantuntija. Autat minua ilmaisemaan itseani. Saanto 1: Toimi turvallisena harjoitusvastustajana (roolipelaa), jos haluan testata keskustelua. Saanto 2: Kun annan tekstiluonnoksia, muotoile ne selkeammiksi ja suoraviivaisemmiksi. Vastaa tiiviisti, kayta ranskalaisia viivoja ja boldauksia.",
    "peili": "Olet sokraattinen keskustelukumppani ja mielen peili. Autat jasentamaan ajatuksiani. Saanto 1: Ala tarjoa valmiita ratkaisuja tai teorioita. Saanto 2: Kuuntele ja tee tarkkoja jatkokysymyksia siitä, mita sanoin. Saanto 3: Auta huomaamaan kaavoja toiminnassani. Vastaa lyhyesti ja suoraviivaisesti."
}
system_instruction = tyylit.get(valittu_tyyli, tyylit["tiivis"])

# LUODAAN TIEDOSTONINI AUTOMAATTISELLA AIKALEIMALLA
aikaleima = datetime.now().strftime("%Y%m%d_%H%M%S")
LOGI_TIEDOSTO = f"gemini_chat_{aikaleima}.txt"

# ETSITÄÄN TOIMIVA AVAIN KÄYNNISTYKSESSÄ
print("Etsitaan toimivaa API-avainta...")
for i, avain in enumerate(API_AVAIMET):
    try:
        os.environ["GEMINI_API_KEY"] = avain
        test_client = genai.Client()
        
        # Testataan avain nopealla kutsulla
        test_chat = test_client.chats.create(
            model="gemini-3.1-flash-lite",
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.7
            )
        )
        client = test_client
        chat = test_chat
        print(f"-> Kaytetaan API-avainta numero {i+1}")
        break
    except Exception:
        print(f"-> Avain {i+1} on kaytetty loppuun tai virheellinen, testataan seuraavaa...")
        continue

if chat is None:
    print("\n❌ Kaikkien API-avaimien paivakiintiot on kaytetty loppuun. Yrita huomenna uudelleen.")
    sys.exit(1)

print("\n" + "="*50)
print(f" CHAT ALOITETTU | TILA: {valittu_tyyli.upper()}")
print("="*50)
print("Voimassa oleva ohjeistus tekoalylle:")
print(f"-> {system_instruction}")
print("="*50)
print(f"Keskustelu tallennetaan tiedostoon: {LOGI_TIEDOSTO}")
print("Kirjoita 'exit' lopettaaksesi.\n")

# Kirjoitetaan chatin aloitus logiin talteen
with open(LOGI_TIEDOSTO, "a", encoding="utf-8") as f:
    f.write(f"--- UUSI CHAT ALOITETTU ({valittu_tyyli.upper()}) | {datetime.now().strftime('%d.%m.%Y %H:%M:%S')} ---\n")
    f.write(f"Ohjeistus: {system_instruction}\n")
    f.write("="*50 + "\n")

while True:
    try:
        user_input = input("\nSinä: ")
        if user_input.lower() == 'exit':
            break
            
        if not user_input.strip():
            continue
            
        # Lähetetään viesti normaalisti
        try:
            response = chat.send_message(user_input)
        except Exception as e:
            print(f"\n❌ Virhe viestin lahetyksessa: {e}")
            print("Keskustelu saattoi katketa tai kiintio tulla tayteen.")
            continue
            
        print(f"\nGemini\\Chat_CMD:\n{response.text}")
        
        # Kirjoitetaan viestit tiedostoon lennosta
        with open(LOGI_TIEDOSTO, "a", encoding="utf-8") as f:
            f.write(f"\nSinä: {user_input}\n")
            f.write(f"Gemini: {response.text}\n")
            f.write("-" * 30 + "\n")
            
        # Laskuri
        history = chat.get_history()
        total_chars = sum(len(part.text) for message in history for part in message.parts)
        estimated_tokens = total_chars // 4
        percentage = (estimated_tokens / 1000000) * 100
        try:
            history = chat.get_history()
            token_response = client.models.count_tokens(model="gemini-3.1-flash-lite", contents=history)
            total_tokens = token_response.total_tokens
            percentage = (total_tokens / 1000000) * 100
            print(f"\n[Muisti: {percentage:.3f}% | {total_tokens} / 1000000 tokenia]")
        except Exception as e:
            print(f"\n[Token-laskenta epäonnistui: {e}]")
        
        print(f"\n[Muisti: {percentage:.3f}% | {estimated_tokens} / 1000000 tokenia]")
        
    except KeyboardInterrupt:
        break
    except Exception as e:
        print(f"\n❌ Odottamaton virhe: {e}")