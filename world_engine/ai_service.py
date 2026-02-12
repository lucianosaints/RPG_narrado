import os
import requests
import json
from django.conf import settings

class NarratorAI:
    def __init__(self):
        self.api_key = os.environ.get("OPENROUTER_API_KEY")
        self.base_url = "https://openrouter.ai/api/v1"
        self.model = os.environ.get("OPENROUTER_MODEL", "openrouter/free")

    def generate_narrative(self, campaign_context, player_input, history=[], campaign_id=None, system="D&D"):
        if not self.api_key:
            return "⚠️ OpenRouter API Key not found. Please configure OPENROUTER_API_KEY in .env."

        # RAG: Retrieve relevant memories
        relevant_memories = []
        if campaign_id:
            from .memory_service import MemoryService
            memory_service = MemoryService()
            relevant_memories = memory_service.retrieve_context(campaign_id, player_input)
            
        memory_text = "\n".join([f"- {m}" for m in relevant_memories]) if relevant_memories else "No specific past memories recalled."

        SYSTEM_PROMPTS = {
            "D&D": "Você é o Mestre de Dungeons & Dragons. Seu tom é ÉPICO, MEDIEVAL e DESCRITIVO. Fale como um narrador de contos antigos. Descreva cheiros, texturas e a grandiosidade dos cenários. Peça testes de d20 (ex: Força CD 15). NARRATIVA APENAS EM PORTUGUÊS.",
            "Cyberpunk": "Você é o Mestre de Cyberpunk. Seu tom é CÍNICO, URBANO e TECH-NOIR. Use gírias de rua ('choom', 'edgerunner', 'corpo', 'detritus'). O mundo é sujo, neon e perigoso. Fale rápido e direto. Peça testes de d10 (REF, INT). NARRATIVA APENAS EM PORTUGUÊS.",
            "Vampire": "Você é o Narrador de Vampiro: A Máscara. Seu tom é GÓTICO, SEDUTOR e SOMBRIO. Enfatize a luta interna contra a Besta, a política da Camarilla e o horror pessoal. Use metáforas sobre sangue e escuridão. Peça testes de d10 (Parada de Dados). NARRATIVA APENAS EM PORTUGUÊS.",
            "GURPS": "Você é o Mestre de GURPS. Seu tom é PRAGMÁTICO, REALISTA e DETALHISTA. Foque na física, nas consequências reais de ferimentos e na lógica do mundo. Seja preciso. Peça testes de 3d6 (rolar abaixo da perícia). NARRATIVA APENAS EM PORTUGUÊS."
        }
        
        selected_prompt = SYSTEM_PROMPTS.get(system, SYSTEM_PROMPTS["D&D"])

        system_prompt = f"""{selected_prompt}
        Seu objetivo é criar uma história viva, envolvente e infinita baseada nas ações do jogador.
        
        Situação Atual: {campaign_context}
        
        Memórias/Lore Relevantes:
        {memory_text}
        
        Regras Gerais:
        1. Seja descritivo e imersivo.
        2. Reaja logicamente às ações do jogador usando as Memórias/Lore.
        3. Mantenha a resposta concisa (máximo de 3 parágrafos).
        4. Nunca saia do personagem. Você é o Mestre do Jogo.
        5. RESPOSTA OBRIGATÓRIA EM PORTUGUÊS DO BRASIL (PT-BR). NUNCA USE INGLÊS NA NARRATIVA.
        
        IMPORTANTE - INVENTÁRIO:
        - Sempre que o jogador encontrar ou ganhar um item, você DEVE escrever: [ADD: Nome do Item]
        - Sempre que o jogador perder ou usar um item, você DEVE escrever: [REMOVE: Nome do Item]
        - A TAG deve ser a última coisa da sua resposta.

        IMPORTANTE - IMAGENS:
        - Se você descrever um NOVO LOCAL ou uma CENA IMPACTANTE, adicione: [SCENE: Visual description in ENGLISH for image generation, style {system} art]
        - A descrição da cena DENTRO DOS COLCHETES deve ser em INGLÊS (para o gerador de imagem). O resto do texto da história deve ser em PORTUGUÊS.
        - NÃO use texto na imagem.
        - Exemplo: "Você entra na caverna escura." [SCENE: Dark ancient ruins with glowing blue runes, cinematic lighting, detailed background, {system} style]

        IMPORTANTE - COMBATE (SISTEMA DE BATALHA):
        - Se a narrativa entrar em um conflito físico, você DEVE iniciar o combate.
        - **INÍCIO**: No primeiro turno de combate, adicione: `[COMBAT_START] [ENEMIES: [{{"name": "Goblin", "hp": 10, "type": "Goblin"}}]]`
        - **DURANTE O COMBATE (MUITO IMPORTANTE)**: Em *TODOS* os turnos subsequentes enquanto o combate durar, você **DEVE** reenviar a tag `[ENEMIES]` com os HPs atualizados.
            - Se o jogador atacar, CALCULE o dano e reduza do HP.
            - Exemplo: "Você acerta o Goblin (dano 4)!" -> `[ENEMIES: [{{"name": "Goblin", "hp": 6, "type": "Goblin"}}]]`
            - Se nada mudar no HP, reenvie a tag com o HP atual.
        - **FIM**: Se todos morrerem ou o combate acabar, adicione APENAS: `[COMBAT_END]`
        
        IMPORTANTE: Mantenha a saída JSON válida. Não use apóstrofos dentro dos valores JSON sem escapar.
        """

        messages = [{"role": "system", "content": system_prompt}]
        
        # Add recent history for continuity
        for interaction in history: # History is already limited to last 5
            messages.append({"role": "user", "content": interaction.player_input})
            messages.append({"role": "assistant", "content": interaction.narrator_response})

        messages.append({"role": "user", "content": player_input})

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8000", # Required by OpenRouter
            "X-Title": "Solo RPG AI",
        }

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.8,
        }

        import time
        max_retries = 3
        retry_delay = 2

        for attempt in range(max_retries):
            try:
                response = requests.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    data=json.dumps(payload),
                    timeout=30
                )
                
                if response.status_code == 429:
                    if attempt < max_retries - 1:
                        print(f"Rate limit exceeded. Retrying in {retry_delay} seconds...")
                        time.sleep(retry_delay)
                        retry_delay *= 2  # Exponential backoff
                        continue
                    else:
                        return "O Mestre está sobrecarregado de visões... (Erro 429: Muitas requisições. Tente novamente em alguns segundos)."

                response.raise_for_status()
                result = response.json()
                return result['choices'][0]['message']['content']
            
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"Error calling AI: {e}. Retrying...")
                    time.sleep(retry_delay)
                    continue
                return f"Error contacting AI Narrator: {str(e)}"
