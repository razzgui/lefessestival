from django.db import migrations, models


def copier_evenement(apps, schema_editor):
    Billet = apps.get_model("festival", "Billet")
    for billet in Billet.objects.all():
        billet.evenements_tmp.add(billet.evenement_id)


def recopier_evenement(apps, schema_editor):
    Billet = apps.get_model("festival", "Billet")
    for billet in Billet.objects.all():
        billet.evenement_id = billet.evenements_tmp.values_list("id", flat=True).first()
        billet.save()


class Migration(migrations.Migration):
    """Un billet peut maintenant donner accès à plusieurs soirées (ex. Pass VIP 2 soirs)."""

    dependencies = [
        ("festival", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="billet",
            name="evenements_tmp",
            field=models.ManyToManyField(related_name="+", to="festival.evenement"),
        ),
        migrations.RunPython(copier_evenement, recopier_evenement),
        migrations.AlterModelOptions(name="billet", options={"ordering": ["prix"]}),
        migrations.RemoveField(model_name="billet", name="evenement"),
        migrations.RenameField(model_name="billet", old_name="evenements_tmp", new_name="evenements"),
        migrations.AlterField(
            model_name="billet",
            name="evenements",
            field=models.ManyToManyField(related_name="billets", to="festival.evenement"),
        ),
    ]
