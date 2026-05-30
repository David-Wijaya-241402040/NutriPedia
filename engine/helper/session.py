import streamlit as st
from engine.algorithm.kbr_penalty import KBRDynamicPenalty

def init_session_state():
    if "kbr"            not in st.session_state: 
        st.session_state.kbr            = KBRDynamicPenalty()

    if "menus"          not in st.session_state: 
        st.session_state.menus          = []

    if "user_profile"   not in st.session_state: 
        st.session_state.user_profile   = {}

    if "pick_count"     not in st.session_state: 
        st.session_state.pick_count     = 0

    if "picked_history" not in st.session_state: 
        st.session_state.picked_history = []
        
    if "meal_cal"       not in st.session_state: 
        st.session_state.meal_cal       = 0
