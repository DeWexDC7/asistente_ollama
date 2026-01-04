import speech_recognition as sr
import requests
from threading import Thread

url = "http://localhost:11434/api/generate"

def escuchar_comando(r, source, timeout=5, phrase_limit=10):
    """Escucha y retorna el texto reconocido de forma optimizada"""
    try:
        audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_limit)
        texto = r.recognize_google(audio, language="es-ES")
        return texto.lower()
    except (sr.UnknownValueError, sr.WaitTimeoutError, sr.RequestError):
        return None

def turn_on_mic(microphone_index=7):
    """Captura de voz optimizada con palabras de activación"""
    r = sr.Recognizer()
    
    # Configuración optimizada del reconocedor
    r.energy_threshold = 300
    r.dynamic_energy_threshold = True
    r.pause_threshold = 0.6  # Reducido para mayor fluidez
    r.non_speaking_duration = 0.5  # Detecta pausas más rápido
    
    with sr.Microphone(device_index=microphone_index) as source:
        # Ajuste rápido de ruido ambiental
        r.adjust_for_ambient_noise(source, duration=1)
        
        print("="*50)
        print("SISTEMA ACTIVADO")
        print("="*50)
        print("Di 'ALFRED' para empezar | 'GRACIAS' para terminar")
        print("="*50 + "\n")
        
        while True:
            print("Esperando 'alfred'...")
            texto = escuchar_comando(r, source, timeout=None, phrase_limit=5)
            
            if texto and "alfred" in texto:
                print("\nActivado! Escuchando...\n")
                mensaje_completo = []
                
                while True:
                    fragmento = escuchar_comando(r, source, timeout=8, phrase_limit=15)
                    
                    if fragmento:
                        if "gracias" in fragmento:
                            fragmento_limpio = fragmento.replace("gracias", "").strip()
                            if fragmento_limpio:
                                mensaje_completo.append(fragmento_limpio)
                            break
                        mensaje_completo.append(fragmento)
                        print(f"> {fragmento}")
                
                texto_final = " ".join(mensaje_completo)
                print("\n" + "="*50)
                print("CAPTURADO:")
                print(texto_final)
                print("="*50 + "\n")
                return texto_final

def ollama_request(texto_prompt):
    """Envía el texto capturado a Ollama de forma optimizada"""
    print("Consultando Ollama (esto puede tardar un momento)...\n")
    
    payload = {
        "model": "llama2",
        "prompt": texto_prompt,
        "stream": False
    }

    try:
        response = requests.post(url, json=payload, timeout=120)  # 2 minutos de timeout
        response.raise_for_status()
        data = response.json()
        return data.get("response", "Error: Sin respuesta")
    except requests.exceptions.Timeout:
        return "Error: La consulta a Ollama excedió el tiempo de espera. El modelo puede estar procesando una consulta muy compleja."
    except requests.exceptions.RequestException as e:
        return f"Error: {e}"


if __name__ == "__main__":
    # Busca el micrófono Jabra automáticamente
    mic_index = 7
    try:
        mic_list = sr.Microphone.list_microphone_names()
        for i, name in enumerate(mic_list):
            if "Jabra" in name.upper():
                mic_index = i
                break
    except:
        pass
    
    print(f"Micrófono: Jabra (índice {mic_index})\n")
    
    # Captura el mensaje
    resultado = turn_on_mic(microphone_index=mic_index)
    
    if resultado:
        # Envía a Ollama y muestra respuesta
        respuesta = ollama_request(resultado)
        print("="*50)
        print("RESPUESTA:")
        print("="*50)
        print(respuesta)
        print("="*50)