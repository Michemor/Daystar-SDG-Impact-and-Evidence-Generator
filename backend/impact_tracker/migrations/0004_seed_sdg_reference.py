from django.db import migrations


GOALS = [
    (1, 'No Poverty', '#E5243B', 'End poverty in all its forms everywhere'),
    (2, 'Zero Hunger', '#DDA63A', 'End hunger, achieve food security and improved nutrition and promote sustainable agriculture'),
    (3, 'Good Health and Well-being', '#4C9F38', 'Ensure healthy lives and promote well-being for all at all ages'),
    (4, 'Quality Education', '#C5192D', 'Ensure inclusive and equitable quality education and promote lifelong learning opportunities for all'),
    (5, 'Gender Equality', '#FF3A21', 'Achieve gender equality and empower all women and girls'),
    (6, 'Clean Water and Sanitation', '#26BDE2', 'Ensure availability and sustainable management of water and sanitation for all'),
    (7, 'Affordable and Clean Energy', '#FCC30B', 'Ensure access to affordable, reliable, sustainable and modern energy for all'),
    (8, 'Decent Work and Economic Growth', '#A21942', 'Promote sustained, inclusive and sustainable economic growth, full and productive employment and decent work for all'),
    (9, 'Industry, Innovation and Infrastructure', '#FD6925', 'Build resilient infrastructure, promote inclusive and sustainable industrialization and foster innovation'),
    (10, 'Reduced Inequalities', '#DD1367', 'Reduce inequality within and among countries'),
    (11, 'Sustainable Cities and Communities', '#FD9D24', 'Make cities and human settlements inclusive, safe, resilient and sustainable'),
    (12, 'Responsible Consumption and Production', '#BF8B2E', 'Ensure sustainable consumption and production patterns'),
    (13, 'Climate Action', '#3F7E44', 'Take urgent action to combat climate change and its impacts'),
    (14, 'Life Below Water', '#0A97D9', 'Conserve and sustainably use the oceans, seas and marine resources for sustainable development'),
    (15, 'Life on Land', '#56C02B', 'Protect, restore and promote sustainable use of terrestrial ecosystems, sustainably manage forests, combat desertification'),
    (16, 'Peace, Justice and Strong Institutions', '#00689D', 'Promote peaceful and inclusive societies for sustainable development, provide access to justice for all'),
    (17, 'Partnerships for the Goals', '#19486A', 'Strengthen the means of implementation and revitalize the global partnership for sustainable development'),
]


def seed_goals(apps, schema_editor):
    goals = apps.get_model("impact_tracker", "SDG").objects.using(schema_editor.connection.alias)
    for number, name, color, description in GOALS:
        goal, created = goals.get_or_create(pk=number, defaults={
            "name": name, "color_code": color, "description": description,
        })
        if not created:
            goal.name = name if goal.name == f"SDG {number}" else goal.name
            goal.color_code = goal.color_code or color
            goal.description = goal.description or description
            goal.save(update_fields=["name", "color_code", "description"])


class Migration(migrations.Migration):
    dependencies = [("impact_tracker", "0003_publication_import_review")]
    operations = [migrations.RunPython(seed_goals, migrations.RunPython.noop)]
