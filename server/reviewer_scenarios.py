"""Fictional reviewer scenarios shared by document generation and portal setup."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    """Commercial submission facts and the starting state for one demo case."""

    number:int
    name:str
    coverage:str
    operations:str
    site:str
    building:int=0
    application_value:int=0
    exposure:str=""
    note:str=""
    stale_claims:bool=False


SCENARIOS=(
    Scenario(1,"Northstar Bike Workshop","Property","Bicycle repairs and indoor retail sales.","Demo site A, Massachusetts",
             building=750_000),
    Scenario(2,"Harborlight Janitorial","General liability","Commercial office cleaning by 24 employees.","Demo site B, Rhode Island",
             exposure="Annual payroll: $860,000"),
    Scenario(3,"Maple Junction Furniture","Both","Furniture warehouse and retail showroom.","Demo site C, Connecticut",
             building=12_000_000,exposure="Annual sales: $4,800,000"),
    Scenario(4,"Rivermill Packaging","Property","Paper carton packing and storage.","Demo site D, Massachusetts",
             building=3_000_000,application_value=2_500_000,note="The schedule and this application were prepared separately."),
    Scenario(5,"Westhaven Bakery","Property","Commercial bread production and distribution.","Demo site E, New Hampshire",
             building=1_800_000,stale_claims=True,note="Prior fire in an oven area. See the incident notice."),
    Scenario(6,"Pinefield Ceramic Studio","Property","Ceramic production and teaching workshops.","Demo site F, Vermont",
             building=2_400_000,note="Guide exception recorded for this demo. Refer for authority review."),
)
