from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator
)


class CareerMatchRequest(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        strict=True
    )

    cv_text: str = Field(
        min_length=1,
        max_length=20000,
        description="The candidate's CV text"
    )

    job_description: str = Field(
        min_length=1,
        max_length=10000,
        description="The target job description"
    )


NonEmptyString = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1
    )
]


class CareerMatchAnalysis(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        strict=True
    )

    matched_required_skills: list[NonEmptyString] = Field(
        description="Required skills demonstrated in the CV"
    )

    undemonstrated_required_skills: list[NonEmptyString] = Field(
        description="Required skills not demonstrated in the CV"
    )

    matched_preferred_skills: list[NonEmptyString] = Field(
        description="Preferred skills demonstrated in the CV"
    )

    undemonstrated_preferred_skills: list[NonEmptyString] = Field(
        description="Preferred skills not demonstrated in the CV"
    )

    experience_analysis: NonEmptyString = Field(
        description="Analysis of relevant professional and project experience"
    )

    recommendations: list[NonEmptyString] = Field(
        description="Constructive and truthful recommendations"
    )

    summary: NonEmptyString = Field(
        description="Overall qualitative assessment of the candidate's alignment"
    )

    @model_validator(mode="after")
    def validate_skill_consistency(self) -> "CareerMatchAnalysis":
        skill_groups = {
            "matched_required_skills": self.matched_required_skills,
            "undemonstrated_required_skills": self.undemonstrated_required_skills,
            "matched_preferred_skills": self.matched_preferred_skills,
            "undemonstrated_preferred_skills": self.undemonstrated_preferred_skills
        }

        seen_skills: dict[str, str] = {}

        for group_name, skills in skill_groups.items():
            for skill in skills:
                normalized_skill = skill.casefold()

                if normalized_skill in seen_skills:
                    previous_group = seen_skills[normalized_skill]

                    raise ValueError(
                        f"Duplicate or conflicting skill '{skill}' "
                        f"in '{previous_group}' and '{group_name}'"
                    )

                seen_skills[normalized_skill] = group_name

        return self

class CareerMatchMetrics(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    required_skill_coverage: float | None = Field(
        ge=0,
        le=100,
        description="Percentage of demonstrated required skills"
    )

    preferred_skill_coverage: float | None = Field(
        ge=0,
        le=100,
        description="Percentage of demonstrated preferred skills"
    )


class CareerMatchResponse(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    analysis: CareerMatchAnalysis
    metrics: CareerMatchMetrics
