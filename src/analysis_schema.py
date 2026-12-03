
"""
ResearchOS v0.7
Structured Research Paper Analysis Schema
"""

from pydantic import BaseModel, Field, model_validator


# ==========================================
# INDIVIDUAL ANALYSIS SECTION
# ==========================================

class AnalysisSection(BaseModel):

    summary: str = Field(
        description="Clear summary based on retrieved evidence",
        min_length=1
    )

    pages: list[int] = Field(
        description="Supporting PDF page numbers"
    )

    evidence_found: bool = Field(
        description="Whether supporting evidence was found"
    )

    @model_validator(mode="after")
    def validate_evidence(self):

        if any(page < 1 for page in self.pages):
            raise ValueError("Page numbers must be positive.")

        if self.evidence_found and not self.pages:
            raise ValueError("Evidence requires page references.")

        if not self.evidence_found and self.pages:
            raise ValueError("Unsupported sections cannot cite pages.")

        return self


# ==========================================
# COMPLETE PAPER ANALYSIS
# ==========================================

class PaperAnalysis(BaseModel):

    research_objective: AnalysisSection

    methodology: AnalysisSection

    dataset: AnalysisSection

    key_findings: AnalysisSection

    limitations: AnalysisSection

    future_research: AnalysisSection

    research_contribution: AnalysisSection
