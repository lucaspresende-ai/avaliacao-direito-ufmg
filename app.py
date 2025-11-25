import streamlit as st
import pandas as pd
import os

# --- CONFIGURAÇÃO ---
INTEGRANTES = [
    "Guilherme Leite Loyola",
    "Juliana Zago Garcia",
    "Lucas Perry Resende",
    "Matheus Silva Franco"
]

PECAS = [
    "1ª Peça: Petição Inicial",
    "2ª Peça: Contestação",
    "3ª Peça: Amicus Curiae",
    "4ª Peça: Parecer MP",
    "5ª Peça: Voto"
]

ARQUIVO_DADOS = "votos_temp.csv"

# --- LÓGICA DO PDF (Opção 4) [cite: 18] ---
def calcular_nota_final(votos):
    if not votos: return 0
    votos = [v for v in votos if pd.notna(v)]
    if not votos: return 0

    counts = {x: votos.count(x) for x in votos}
    max_repeticoes = max(counts.values())

    # Regra 1: Empate/Maioria [cite: 18]
    # Se uma nota se repete (ex: 2, 2, 1), ela prevalece.
    # O PDF diz: "havendo empate... valerá a maior nota".
    if max_repeticoes > 1:
        modas = [k for k, v in counts.items() if v == max_repeticoes]
        return max(modas)
        
    # Regra 2: Avaliações diversas (Média) [cite: 18]
    media = sum(votos) / len(votos)
    decimal = media - int(media)
    
    # Arredondamento conforme PDF [cite: 16, 17]
    if decimal >= 0.5:
        return int(media) + 1 # Inteiro seguinte
    else:
        return int(media) # Inteiro antecedente

# --- INTERFACE ---
st.set_page_config(page_title="Avaliação Grupo X", page_icon="⚖️")
st.title("⚖️ Escrutinador Sigiloso")
st.markdown("**Instrução:** Escolha seu nome, dê as notas e clique em Enviar. O resultado sai quando todos votarem.")

# Carregar dados
if os.path.exists(ARQUIVO_DADOS):
    df_votos = pd.read_csv(ARQUIVO_DADOS)
else:
    df_votos = pd.DataFrame(columns=["Avaliador", "Avaliado", "Peca", "Nota"])

quem_sou_eu = st.selectbox("Identifique-se:", ["Selecione..."] + INTEGRANTES)

if quem_sou_eu != "Selecione...":
    votantes = df_votos["Avaliador"].unique().tolist()
    
    # TELA DE RESULTADO (Aparece quando temos 4 votantes únicos)
    if len(votantes) >= 4:
        st.success("✅ Votação Concluída!")
        st.write("Abaixo está a tabela final calculada segundo a Opção 4 do Regulamento.")
        
        tabela_final = pd.DataFrame(index=INTEGRANTES, columns=PECAS)
        
        for membro in INTEGRANTES:
            soma = 0
            for peca in PECAS:
                notas = df_votos[(df_votos["Avaliado"]==membro) & (df_votos["Peca"]==peca)]["Nota"].tolist()
                final = calcular_nota_final(notas)
                tabela_final.at[membro, peca] = final
                soma += final
            tabela_final.at[membro, "SOMA (Máx 15)"] = soma

        st.table(tabela_final)
        
        # Botão para baixar (Segurança)
        csv = tabela_final.to_csv().encode('utf-8')
        st.download_button("📥 Baixar Tabela Final (CSV)", csv, "resultado_final.csv", "text/csv")
        
        # Bônus [cite: 23]
        vals = tabela_final["SOMA (Máx 15)"].tolist()
        if all(v >= 13 for v in vals):
            st.balloons()
            st.info("PARABÉNS! Todos ficaram entre 13-15. O grupo todo recebe nota 10! [cite: 23]")

    # TELA DE VOTAÇÃO
    elif quem_sou_eu in votantes:
        st.warning("Seus votos já foram computados. Aguarde os outros.")
    else:
        with st.form("voto"):
            st.write(f"Olá, **{quem_sou_eu}**. Avalie seus colegas (não avalie a si mesmo).")
            # Loop simples para criar o form
            dados_temp = []
            for peca in PECAS:
                st.markdown(f"--- \n**{peca}**")
                for colega in INTEGRANTES:
                    if colega == quem_sou_eu: continue
                    nota = st.radio(f"Nota para {colega}", [0, 1, 2, 3], key=f"{peca}{colega}", horizontal=True)
                    dados_temp.append({"Avaliador": quem_sou_eu, "Avaliado": colega, "Peca": peca, "Nota": nota})
            
            if st.form_submit_button("Confirmar Votos"):
                novo_df = pd.DataFrame(dados_temp)
                df_final = pd.concat([df_votos, novo_df], ignore_index=True)
                df_final.to_csv(ARQUIVO_DADOS, index=False)
                st.success("Votos salvos! Atualize a página.")
