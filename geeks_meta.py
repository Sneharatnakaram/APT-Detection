import pandas as pd
import networkx as nx
import numpy as np
from node2vec import Node2Vec
from sklearn.metrics.pairwise import cosine_similarity
import random

# --- 1. SETUP: Load the actual geek_events.csv file ---
FILE_NAME = "geek_events.csv"

print(f"⚙️ Attempting to load data from: {FILE_NAME}...")
try:
    df = pd.read_csv(FILE_NAME)
    # Check for the essential columns
    required_cols = ["src_node", "dst_node", "action", "technique_id"]
    if not all(col in df.columns for col in required_cols):
        raise ValueError(f"File is missing required columns: {required_cols}")

    print(f"✅ Data loaded successfully. Total events: {len(df)}")
except FileNotFoundError:
    print(f"❌ ERROR: '{FILE_NAME}' not found. Please ensure the file is in the same directory as the script.")
    # Stop execution if the file is not found
    exit()
except ValueError as e:
    print(f"❌ ERROR: Data structure issue. {e}")
    exit()

# Filter out any rows where technique_id is missing or null, 
# as grouping is essential for this approach.
df = df.dropna(subset=['technique_id'])

# ----------------------------------------------------------------

## 2. Group by Technique and Build Graphs
print("\n🏗️ Building NetworkX graphs for each ATT&CK technique...")
grouped = df.groupby("technique_id")
graphs = {}

# Ensure we have enough techniques to split into Known/Unseen
if len(grouped) < 3:
    print(f"❌ ERROR: Found only {len(grouped)} unique techniques. Need at least 3 to perform a Known/Unseen split.")
    exit()

for tech, data in grouped:
    # Use src_node and dst_node as nodes, action as edge attribute
    G = nx.from_pandas_edgelist(
        data, 
        source="src_node", 
        target="dst_node", 
        edge_attr="action",
        create_using=nx.DiGraph() # Directed graph is more accurate for events
    )
    # Skip graphs with too few nodes (Node2Vec requires a minimum)
    if G.number_of_nodes() < 5:
        # print(f"   Skipping {tech} (too few nodes: {G.number_of_nodes()})") # Optional print
        continue
    graphs[tech] = G
print(f"✅ Graphs created for {len(graphs)} techniques.")

# Check again after graph creation
if len(graphs) < 3:
    print(f"❌ ERROR: Only {len(graphs)} valid graphs remain after filtering. Cannot proceed with meta-learning simulation.")
    exit()


## 3. Compute Graph Embeddings (Simplified: Mean Node2Vec Vector)
print("\n🧠 Computing graph embeddings using Node2Vec...")
embeddings = {}
EMBEDDING_DIM = 64 # Dimension of the learned vector representation

for tech, G in graphs.items():
    # Node2Vec parameters set for quick computation; you can increase walk_length/num_walks for better quality
    try:
        node2vec = Node2Vec(
            G, dimensions=EMBEDDING_DIM, walk_length=10, num_walks=20, workers=1, seed=42
        )
        model = node2vec.fit(window=10, min_count=1, batch_words=4)
        
        # Aggregate node embeddings into a single graph embedding
        tech_emb = np.mean(
            [model.wv[n] for n in G.nodes() if n in model.wv], axis=0
        )
        embeddings[tech] = tech_emb
    except Exception as e:
        print(f"   Error processing {tech}: {e}. Skipping.")

print(f"✅ Embeddings computed for {len(embeddings)} techniques.")

# ----------------------------------------------------------------

## 4. Meta-Learning Simulation: Split into Known and Unseen
all_techniques = list(embeddings.keys())
# We will use the last two unique techniques from your dataset as the 'unseen' attacks
UNSEEN_COUNT = 2
KNOWN_TECHNIQUES = all_techniques[:-UNSEEN_COUNT] 
UNSEEN_TECHNIQUES = all_techniques[-UNSEEN_COUNT:]

print("\n🚀 Meta-Learning Simulation Setup:")
print(f"   Known Techniques (Train Set): {KNOWN_TECHNIQUES}")
print(f"   Unseen Techniques (Test Set): {UNSEEN_TECHNIQUES}")

# Prepare 'Known' knowledge base
known_keys = KNOWN_TECHNIQUES
known_vecs = np.array([embeddings[tech] for tech in known_keys])

## 5. Knowledge-Guided Anomaly Scoring
print("\n📊 Calculating Anomaly Scores for Unseen Techniques...")

for unseen_tech in UNSEEN_TECHNIQUES:
    if unseen_tech not in embeddings:
        print(f"\n--- Technique: **{unseen_tech}** ---")
        print("  Skipped: Embedding failed to compute.")
        continue

    new_graph_vec = embeddings[unseen_tech].reshape(1, -1)
    
    # Calculate Cosine Similarity 
    sims = cosine_similarity(new_graph_vec, known_vecs)
    
    # Find the maximum similarity (how close it is to the most similar known attack)
    max_sim = np.max(sims)
    
    # Anomaly Score = 1 - Maximum Similarity
    anomaly_score = 1 - max_sim 
    
    # --- Interpretation ---
    if anomaly_score > 0.7:
        label = "⚠️ HIGH Anomaly (Potentially New APT/Unseen Pattern)"
    elif anomaly_score > 0.4:
        label = "🟡 MEDIUM Anomaly (Weak match, highly suspicious)"
    else:
        label = "🟢 LOW Anomaly (Behavior highly similar to a Known APT)"
    
    # Identify the closest known technique for explanation
    closest_tech_index = np.argmax(sims)
    closest_tech_id = known_keys[closest_tech_index]
    
    print(f"\n--- Technique: **{unseen_tech}** ---")
    print(f"  Max Similarity to Known Attacks: **{max_sim:.4f}** (Closest: {closest_tech_id})")
    print(f"  Knowledge-Guided Anomaly Score: **{anomaly_score:.4f}**")
    print(f"  Classification: **{label}**")

print("\n---")
print("🏁 Knowledge-guided anomaly detection complete using your actual event data.")