from sentence_transformers import SentenceTransformer

class ModelRegistry:
    _instances = {}

    @classmethod
    def get_sentence_transformer(cls, model_name="all-MiniLM-L6-v2"):
        if model_name not in cls._instances:
            print(f"Loading model {model_name}...")
            cls._instances[model_name] = SentenceTransformer(model_name)
        return cls._instances[model_name]
