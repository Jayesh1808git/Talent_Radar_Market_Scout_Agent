def normalize_skill(skill: str) -> str:
    """
    Convert common skill variations into standard names.
    """

    cleaned = " ".join(skill.strip().split())
    key = cleaned.lower()

    aliases = {
        "postgres": "PostgreSQL",
        "postgresql": "PostgreSQL",
        "k8s": "Kubernetes",
        "kubernetes": "Kubernetes",
        "js": "JavaScript",
        "javascript": "JavaScript",
        "ts": "TypeScript",
        "typescript": "TypeScript",
        "gen ai": "Generative AI",
        "genai": "Generative AI",
        "generative ai": "Generative AI",
        "ml": "Machine Learning",
        "machine learning": "Machine Learning",
        "llms": "LLMs",
        "large language models": "LLMs",
        "large language model": "LLMs",
        "nodejs": "Node.js",
        "node.js": "Node.js",
        "reactjs": "React",
        "react.js": "React",
    }

    return aliases.get(key, cleaned)