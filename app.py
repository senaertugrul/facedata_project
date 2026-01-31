import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import pandas as pd
import json

# Page Config
st.set_page_config(page_title="FaceData Pro", layout="wide")

st.title("🌐 FaceData Pro: NoSQL Graph Database")
st.subheader("Social Network Modeling with NetworkX")

# Step 1: Initialize Graph in session state
if 'social_graph' not in st.session_state:
    G = nx.Graph()
    # Seed users
    seed_users = [
        ("Alicia", {"city": "Madrid", "interest": "Technology"}),
        ("Bob", {"city": "Barcelona", "interest": "Music"}),
        ("Carlos", {"city": "Sevilla", "interest": "Sports"}),
        ("Diana", {"city": "Madrid", "interest": "Technology"}),
        ("Edu", {"city": "Valencia", "interest": "Music"})
    ]
    G.add_nodes_from(seed_users)
    st.session_state.social_graph = G

# Sidebar: User Registration & Connections
with st.sidebar:
    st.header("👤 User Management")
    with st.form("user_form"):
        new_user = st.text_input("New User Name")
        city = st.text_input("City")
        interest = st.selectbox("Interest", ["Music", "Sports", "Technology", "Cinema"])
        if st.form_submit_button("Register User"):
            if new_user and not st.session_state.social_graph.has_node(new_user):
                st.session_state.social_graph.add_node(new_user, city=city, interest=interest)
                st.success(f"User {new_user} registered!")
            else:
                st.error("User exists or name empty.")

    st.header("🤝 Create Friendship")
    all_users = list(st.session_state.social_graph.nodes())
    user1 = st.selectbox("User 1", all_users, key="u1")
    user2 = st.selectbox("User 2", all_users, key="u2")
    if st.button("Connect Friends"):
        if user1 != user2:
            st.session_state.social_graph.add_edge(user1, user2)
            st.success(f"Connected {user1} and {user2}!")

# Main Tabs
tab1, tab2, tab3 = st.tabs(["📊 Network Graph", "💡 Recommendations", "📥 Data Export"])

with tab1:
    st.header("Social Network Visualization")
    G = st.session_state.social_graph
    
    # Logic for colors based on interests
    color_map = []
    for node in G:
        interest = G.nodes[node].get('interest', 'Default')
        if interest == "Technology": color_map.append('skyblue')
        elif interest == "Music": color_map.append('lightgreen')
        elif interest == "Sports": color_map.append('orange')
        elif interest == "Cinema": color_map.append('pink')
        else: color_map.append('grey')

    fig, ax = plt.subplots(figsize=(10, 6))
    pos = nx.spring_layout(G)
    nx.draw(G, pos, with_labels=True, node_color=color_map, node_size=1500, font_size=10, ax=ax)
    st.pyplot(fig)

with tab2:
    st.header("Algorithm: Friends of Friends")
    target_user = st.selectbox("Get recommendations for:", all_users)
    
    if target_user:
        G = st.session_state.social_graph
        target_interest = G.nodes[target_user].get('interest')
        recommendations = []
        
        # Algorithm: Friends of Friends with same interest
        friends = set(G.neighbors(target_user))
        for friend in friends:
            fof = set(G.neighbors(friend))
            for person in fof:
                if person != target_user and person not in friends:
                    if G.nodes[person].get('interest') == target_interest:
                        recommendations.append(person)
        
        unique_recs = list(set(recommendations))
        if unique_recs:
            for rec in unique_recs:
                st.write(f"✅ **Recommendation:** {rec}")
                st.caption(f"Reason: Friend of your friend and also likes {target_interest}.")
        else:
            st.info("No new matching recommendations found in your extended circle.")

with tab3:
    st.header("Infrastructure & Export")
    # Export to JSON logic
    graph_data = nx.node_link_data(st.session_state.social_graph)
    json_string = json.dumps(graph_data)
    
    st.download_button(
        label="Download Network JSON",
        file_name="network_data.json",
        mime="application/json",
        data=json_string
    )
    st.write("💡 **Why JSON for Graphs?** Unlike CSV, JSON represents nested relationships and connections natively, making it ideal for non-linear data structures like social networks.")
