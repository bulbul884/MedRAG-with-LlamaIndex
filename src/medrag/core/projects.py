from dataclasses import dataclass, field


@dataclass
class ProjectConfig:
    """Configuration for an individual RAG project."""

    project_id: str
    name: str
    description: str
    settings: dict = field(default_factory=dict)


class ProjectRegistry:
    """Register and manage RAG project configurations."""

    def __init__(self):
        self._projects: dict[str, ProjectConfig] = {}

    def register(self, project: ProjectConfig) -> None:
        """Register a new project."""

        if project.project_id in self._projects:
            raise ValueError(
                f"Project already registered: {project.project_id}"
            )

        self._projects[project.project_id] = project

    def get(self, project_id: str) -> ProjectConfig:
        """Retrieve a project by its ID."""

        if project_id not in self._projects:
            raise KeyError(f"Project not found: {project_id}")

        return self._projects[project_id]

    def list_projects(self) -> list[ProjectConfig]:
        """Return all registered projects."""

        return list(self._projects.values())


# Create the registry and register MedRAG.
project_registry = ProjectRegistry()

project_registry.register(
    ProjectConfig(
        project_id="medrag",
        name="Medical RAG",
        description="Clinical guideline question-answering system.",
        settings={
            "embedding_model": "BAAI/bge-small-en-v1.5",
            "vector_store": "qdrant",
        },
    )
)
