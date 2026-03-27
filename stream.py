"""
Vamos usar o streamlit para mostrar um simples UI para o usuário onde ele vai poder interagir com o sistema sem ser pelo terminal
Eu queria que o usuário continuasse logado ao atualizar a página ou reiniciar o script. Pra isso usei o st components CookieManager
Ficou um pouco confuso porque tive que acrescentar um modo "fazendo logout" para funcionar. Mais para frente tentarei melhorar
"""

import streamlit as st
import extra_streamlit_components as stx
from gestao_usuarios import Usuarios
import time

gestao = Usuarios()
cookie_manager = stx.CookieManager()

if "usuario_logado" not in st.session_state:
    st.session_state.usuario_logado = None

if "fazendo_logout" not in st.session_state:
    st.session_state.fazendo_logout = False

if st.session_state.usuario_logado == None and not st.session_state.fazendo_logout:
    token_salvo = cookie_manager.get("session_token")
    if token_salvo:
        usuario = gestao.checa_token(token_salvo)
        if usuario:
            st.session_state.usuario_logado = usuario

if st.session_state.usuario_logado:
    st.success(f"Bem vindo de volta, {st.session_state.usuario_logado}!")
    if st.button("Sair"):
        st.session_state.fazendo_logout = True
        st.session_state.usuario_logado = None
        gestao.desloga_usuario()
        cookie_manager.delete("session_token")
        time.sleep(0.5)
        st.session_state.fazendo_logout = False
        st.rerun()
else:
    with st.form("login"):
        username = st.text_input("Usuário")
        senha = st.text_input("Senha", type="password")
        if st.form_submit_button("Entrar"):
            usuario = gestao.valida_usuario(username, senha)
            if usuario:
                token = gestao.cria_token(username)
                cookie_manager.set("session_token", token, max_age=86400)
                st.session_state.usuario_logado = usuario
                time.sleep(0.3)
                st.rerun()
            else:
                st.error("Usuário ou senha inválidos.")
