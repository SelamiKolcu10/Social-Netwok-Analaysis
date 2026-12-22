"""SAHİBİ: Yunus — Node2Vec. Çıktı: outputs/embeddings.csv"""
import networkx as nx
import pandas as pd

def node2vec_vectors(U: nx.Graph, dim=32, seed=42) -> pd.DataFrame:
    from node2vec import Node2Vec
    n2v = Node2Vec(U, dimensions=dim, walk_length=20, num_walks=100,
                   weight_key="count", workers=1, seed=seed, quiet=True)
    model = n2v.fit(window=5, min_count=1, seed=seed)
    return pd.DataFrame({c: model.wv[str(c)] for c in U}).T.rename_axis("club")


def project_2d(emb: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
    """Arayüzde çizmek için vektörleri PCA ile 2 boyuta indirir."""
    from sklearn.decomposition import PCA
    xy = PCA(n_components=2, random_state=seed).fit_transform(emb.to_numpy(float))
    return pd.DataFrame({"club": emb.index, "x": xy[:, 0], "y": xy[:, 1]})
