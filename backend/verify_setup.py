import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "daystar_sdg.settings")
django.setup()

from impact_tracker.models import SDG, Project, Department

def verify():
    # 1. Create Department
    dept, _ = Department.objects.get_or_create(name="Computer Science", code="CS")
    print(f"Verified Department: {dept.name}")

    # 2. Create SDGs
    if not SDG.objects.exists():
        SDG.objects.create(id=1, name="No Poverty", description="End poverty...", color_code="#E5243B")
        print("Created SDG 1")
    
    # 3. Create Project
    proj, _ = Project.objects.get_or_create(
        title="AI for Poverty Alleviation",
        defaults={'department': dept, 'raw_metadata': {'source': 'test'}}
    )
    print(f"Verified Project: {proj.title}")

    print("Success! Models are working.")

if __name__ == "__main__":
    verify()
