"""Pinned CPU SentenceTransformer embeddings, used only for alias discovery."""
def load_model(config,cache_folder):
    import random
    import numpy as np
    import torch
    from sentence_transformers import SentenceTransformer
    seed=int(config['random_seed']);random.seed(seed);np.random.seed(seed);torch.manual_seed(seed)
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    return SentenceTransformer(config['model'],revision=config['revision'],device='cpu',cache_folder=str(cache_folder))
