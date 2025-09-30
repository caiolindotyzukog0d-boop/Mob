st.set_page_config(
    page_title="Ultra Dashboard IA",
    layout="wide",
    initial_sidebar_state="expanded",
)

# CSS customizado para tema dark/light
theme = st.sidebar.selectbox("Escolha o tema:", ["💡 Claro", "🌙 Escuro"])
if theme == "🌙 Escuro":
    st.markdown("""
        <style>
        body { background-color: #121212; color: #e0e0e0; }
        .stButton>button { background-color: #1f1f1f; color: #e0e0e0; }
        .stTextInput>div>input { background-color: #1f1f1f; color: #e0e0e0; }
        </style>
    """, unsafe_allow_html=True)
# --------------------------
# Funções auxiliares
# --------------------------
def ler_pdf(file):
    pdf = PdfReader(file)
    texto = ""
    for page in pdf.pages:
        texto += page.extract_text()
    return texto

def gerar_resposta_ia(user_input, contexto=""):
    mensagem = f"{contexto}\n\nUsuário: {user_input}" if contexto else user_input
    resposta = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "Você é um assistente útil, profissional e claro."},
            {"role": "user", "content": mensagem},
        ],
        temperature=0.7
    )
    return resposta.choices[0].message.content

# --------------------------
# Sidebar
# --------------------------
st.sidebar.title("📌 Menu")
menu = st.sidebar.radio("Seção:", ["🏠 Home", "💬 Chat IA", "📂 Upload & Análise", "⚙️ Parâmetros", "📊 Visualizações"])
# Home
# --------------------------
if menu == "🏠 Home":
    st.title("🤖 Ultra Dashboard de IA")
    st.write("Bem-vindo ao Ultra Dashboard IA! Funcionalidades avançadas para análise e chat interativo com IA.")
    st.image("https://images.unsplash.com/photo-1581091215364-0a8f4fa13426?ixlib=rb-4.0.3&auto=format&fit=crop&w=1350&q=80", use_column_width=True)

# --------------------------
# Chat com IA (atualização em tempo real)
# --------------------------
elif menu == "💬 Chat IA":
    st.title("💬 Chat com IA")
    
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "arquivo_texto" not in st.session_state:
        st.session_state.arquivo_texto = ""

    user_input = st.text_input("Digite sua pergunta:")
    chat_container = st.container()
    
    if user_input:
        placeholder = chat_container.empty()
        placeholder.markdown(f"<div style='background-color:#1e88e5;padding:10px;border-radius:8px;color:white;margin-bottom:5px'><b>Você:</b> {user_input}</div>", unsafe_allow_html=True)
        # Mensagem de carregamento animada
        status_placeholder = chat_container.empty()
        status_placeholder.info("IA está pensando...")
        time.sleep(0.5)  # Simula delay
        ia_resposta = gerar_resposta_ia(user_input, st.session_state.arquivo_texto)
        status_placeholder.empty()
        placeholder.markdown(f"<div style='background-color:#ffc107;padding:10px;border-radius:8px;margin-bottom:10px'><b>IA:</b> {ia_resposta}</div>", unsafe_allow_html=True)
        st.session_state.chat_history.append({"user": user_input, "ia": ia_resposta})

    # Mostra histórico do chat
    for chat in st.session_state.chat_history:
        chat_container.markdown(f"<div style='background-color:#1e88e5;padding:10px;border-radius:8px;color:white;margin-bottom:5px'><b>Você:</b> {chat['user']}</div>", unsafe_allow_html=True)
        chat_container.markdown(f"<div style='background-color:#ffc107;padding:10px;border-radius:8px;margin-bottom:10px'><b>IA:</b> {chat['ia']}</div>", unsafe_allow_html=True)
# --------------------------
# Upload e Análise
# --------------------------
elif menu == "📂 Upload & Análise":
    st.title("📂 Upload e Análise de Arquivos")
    uploaded_files = st.file_uploader("Envie arquivos CSV ou PDF (múltiplos)", type=["csv", "pdf"], accept_multiple_files=True)
    
    arquivo_texto_total = ""
    for uploaded_file in uploaded_files:
        if uploaded_file.type == "application/pdf":
            texto_pdf = ler_pdf(uploaded_file)
            st.success(f"✅ PDF '{uploaded_file.name}' carregado e processado")
            st.text_area(f"Visualização de {uploaded_file.name}", texto_pdf, height=200)
            arquivo_texto_total += texto_pdf + "\n"
        elif uploaded_file.type == "text/csv":
            df = pd.read_csv(uploaded_file)
            st.success(f"✅ CSV '{uploaded_file.name}' carregado")
            st.dataframe(df)
            st.write("Estatísticas descritivas:")
            st.write(df.describe())
            
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if numeric_cols:
                x_col = st.selectbox(f"Eixo X ({uploaded_file.name})", numeric_cols, key=uploaded_file.name+"x")
                y_col = st.selectbox(f"Eixo Y ({uploaded_file.name})", numeric_cols, key=uploaded_file.name+"y")
                fig = px.scatter(df, x=x_col, y=y_col, size=y_col, color=y_col, hover_data=df.columns)
                st.plotly_chart(fig, use_container_width=True)
            
            arquivo_texto_total += df.to_string() + "\n"
    
    st.session_state.arquivo_texto = arquivo_texto_total
# --------------------------
# Parâmetros
# --------------------------
elif menu == "⚙️ Parâmetros":
    st.title("⚙️ Ajuste de Parâmetros de IA")
    with st.form("ai_params_form"):
        taxa_aprendizado = st.slider("Taxa de aprendizado:", 0.001, 0.1, 0.01)
        epocas = st.number_input("Número de épocas:", min_value=1, max_value=1000, value=10)
        botao_enviar = st.form_submit_button("Salvar parâmetros")
        if botao_enviar:
            st.success(f"Parâmetros salvos: Taxa de aprendizado = {taxa_aprendizado}, Épocas = {epocas}")

# --------------------------
# Visualizações Avançadas
# --------------------------
elif menu == "📊 Visualizações":
    st.title("📊 Visualizações Avançadas")
    if st.button("Gerar dados aleatórios"):
        data = pd.DataFrame(np.random.randn(150, 3), columns=["A", "B", "C"])
        st.subheader("Gráfico de Linhas Interativo")
        fig_line = px.line(data, y=data.columns, title="Gráfico de Linhas Aleatório", template="plotly_dark" if theme=="🌙 Escuro" else "plotly_white")
        st.plotly_chart(fig_line, use_container_width=True)
        
        st.subheader("Gráfico de Barras Interativo")
        fig_bar = px.bar(data, y=data.columns, title="Gráfico de Barras Aleatório", template="plotly_dark" if theme=="🌙 Escuro" else "plotly_white")
        st.plotly_chart(fig_bar, use_container_width=True)
        
        st.subheader("Tabela de Dados")
        st.dataframe(data)
