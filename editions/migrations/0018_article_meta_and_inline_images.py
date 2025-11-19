from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('editions', '0017_advertisement'),
    ]

    operations = [
        migrations.AddField(
            model_name='article',
            name='image_alt_text',
            field=models.CharField(blank=True, default='', help_text='Custom ALT text for accessibility and SEO', max_length=255),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='article',
            name='meta_description',
            field=models.TextField(blank=True, default='', help_text='Custom description used in SEO and social previews'),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='article',
            name='meta_title',
            field=models.CharField(blank=True, default='', help_text='Overrides the default page title for this article', max_length=255),
            preserve_default=False,
        ),
        migrations.CreateModel(
            name='ArticleInlineImage',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('image', models.ImageField(upload_to='articles/inline/')),
                ('alt_text', models.CharField(blank=True, help_text='ALT text that describes the inline image', max_length=255)),
                ('caption', models.CharField(blank=True, max_length=255)),
                ('insert_at', models.PositiveIntegerField(default=0, help_text='Paragraph index after which this image should appear (0 = before the first paragraph).')),
                ('order', models.PositiveIntegerField(default=0, help_text='Ordering for images within the same paragraph slot.')),
                ('alignment', models.CharField(choices=[('center', 'Centered'), ('full', 'Full width'), ('left', 'Float left'), ('right', 'Float right')], default='center', max_length=12)),
                ('use_original_size', models.BooleanField(default=True, help_text='Keep the uploaded width on desktop (while remaining responsive on smaller screens).')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('article', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='inline_images', to='editions.article')),
            ],
            options={
                'verbose_name': 'Inline image',
                'verbose_name_plural': 'Inline images',
                'ordering': ['insert_at', 'order', 'id'],
            },
        ),
    ]

