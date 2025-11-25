import streamlit as st
import pandas as pd
import os
import time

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

# --- LÓGICA DO PDF (Opção 4) ---
def calcular_nota_final(votos):
    if not votos: return 0
    votos = [v for v in votos if pd.notna(v)]
    if not votos: return 0

    counts = {x: votos.count(x) for x in votos}
    max_repeticoes = max(counts.values())

    # Regra 1: Empate/Maioria (PDF: "havendo empate... valerá a maior nota")
    if max_repeticoes > 1:
        modas = [k for k, v in counts.items() if v == max_repeticoes]
        return max(modas)
        
    # Regra 2: Média com arredondamento (PDF: >=0.5 cima, <0.5 baixo)
    media = sum(votos) / len(votos)
    decimal = media - int(media)
    
    if decimal >= 0.5:
        return int(media) + 1
    else:
        return int(media)

# --- INTERFACE ---
st.set_page_config(page_title="Avaliação Grupo X", page_icon="⚖️")

# 1. Carregar ou criar banco de dados
if os.path.exists(ARQUIVO_DADOS):
    try:
        df_votos = pd.read_csv(ARQUIVO_DADOS)
    except:
        df_votos = pd.DataFrame(columns=["Avaliador", "Avaliado", "Peca", "Nota"])
else:
    df_votos = pd.DataFrame(columns=["Avaliador", "Avaliado", "Peca", "Nota"])

# 2. Contagem de Votos
votantes_unicos = df_votos["Avaliador"].unique().tolist()
num_votos = len(votantes_unicos)
total_esperado = 4

st.title("⚖️ Escrutinador Sigiloso")

# --- CONTADOR E STATUS ---
col1, col2 = st.columns([3, 1])
with col1:
    st.progress(num_votos / total_esperado)
with col2:
    st.metric("Votos Computados", f"{num_votos}/{total_esperado}")

if st.button("🔄 Atualizar Status (Clique aqui para ver se alguém votou)"):
    st.rerun()

st.divider()

# --- CENÁRIO A: VOTAÇÃO CONCLUÍDA (4/4) ---
if num_votos >= total_esperado:
    st.success("✅ Votação encerrada! Todos os 4 integrantes votaram.")
    st.subheader("📄 Resultado Final (Opção 4 do Regulamento)")
    
    tabela_final = pd.DataFrame(index=INTEGRANTES, columns=PECAS)
    
    for membro in INTEGRANTES:
        soma = 0
        for peca in PECAS:
            # Filtra os votos que esse membro recebeu nessa peça
            notas = df_votos[(df_votos["Avaliado"]==membro) & (df_votos["Peca"]==peca)]["Nota"].tolist()
            final = calcular_nota_final(notas)
            tabela_final.at[membro, peca] = final
            soma += final
        tabela_final.at[membro, "SOMA (Máx 15)"] = soma

    st.table(tabela_final)
    
    # Download
    csv = tabela_final.to_csv().encode('utf-8')
    st.download_button("📥 Baixar Resultado Final", csv, "resultado_final_grupo.csv", "text/csv")
    
    # Bônus (Regra do PDF: Se todos 13-15, nota 10 para o grupo)
    vals = tabela_final["SOMA (Máx 15)"].tolist()
    if all(v >= 13 for v in vals):
        st.balloons()
        st.info("🌟 PARABÉNS! Todos ficaram entre 13 e 15 pontos. O grupo todo recebe nota máxima!")

# --- CENÁRIO B: VOTAÇÃO EM ANDAMENTO ---
else:
    quem_sou_eu = st.selectbox("Quem é você?", ["Selecione seu nome..."] + INTEGRANTES)

    if quem_sou_eu != "Selecione seu nome...":
        # Verifica se essa pessoa já votou
        if quem_sou_eu in votantes_unicos:
            st.warning(f"Obrigado, {quem_sou_eu}. Seus votos já foram computados.")
            st.info("Aguarde os demais colegas votarem. Clique no botão 'Atualizar Status' acima para checar.")
        
        else:
            st.write(f"Olá, **{quem_sou_eu}**. Avalie seus colegas abaixo.")
            st.caption("Nota: Você não verá seu próprio nome nas opções (regra de sigilo).")
            
            with st.form("form_votacao"):
                dados_temp = []
                for peca in PECAS:
                    st.markdown(f"**{peca}**")
                    col_a, col_b, col_c = st.columns(3)
                    cols_list = [col_a, col_b, col_c]
                    idx = 0
                    
                    for colega in INTEGRANTES:
                        if colega == quem_sou_eu: continue # Pula o próprio nome
                        
                        with cols_list[idx]:
                            nota = st.radio(
                                f"{colega.split()[0]}", 
                                [0, 1, 2, 3], 
                                key=f"{peca}_{colega}", 
                                horizontal=True
                            )
                            dados_temp.append({
                                "Avaliador": quem_sou_eu, 
                                "Avaliado": colega, 
                                "Peca": peca, 
                                "Nota": nota
                            })
                        idx += 1
                    st.divider()
                
                enviar = st.form_submit_button("🔒 Confirmar e Enviar Votos")
                
                if enviar:
                    novo_df = pd.DataFrame(dados_temp)
                    # Concatena com o banco de dados existente
                    df_final = pd.concat([df_votos, novo_df], ignore_index=True)
                    df_final.to_csv(ARQUIVO_DADOS, index=False)
                    
                    st.success("Votos salvos com sucesso!")
                    time.sleep(1) # Dá um segundinho pro usuário ler
                    st.rerun() # FORÇA A PÁGINA A RECARREGAR E ATUALIZAR O CONTADOR
