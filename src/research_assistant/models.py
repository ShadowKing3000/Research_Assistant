from dataclasses import dataclass, field


@dataclass
class Paper:
    paper_title: str
    domain: str | None = None
    research_question: str | None = None
    methods: list[str] = field(default_factory=list)
    maths_involved: str | None = None
    success_metrics: list[str] = field(default_factory=list)
    deployment_technique: str | None = None
    main_findings: list[str] = field(default_factory=list)
    limitations: list[str] = field(default_factory=list)
    evidence: list[str] = field(default_factory=list)
    references: list[str] = field(default_factory=list)
    abstract: str | None = None
    authors: list[str] = field(default_factory=list)
    publication_year: int | None = None
    source_url: str | None = None


@dataclass
class EvidenceItem:
    label: str
    excerpt: str
    source_location: str


@dataclass
class PaperAnalysis:
    methodology: list[str]
    findings: list[str]
    limitations: list[str]
    evidence: list[EvidenceItem] = field(default_factory=list)
@dataclass
class ResearchRecord:
    paper: Paper
    analysis: PaperAnalysis | None = None