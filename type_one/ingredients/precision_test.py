from types import SimpleNamespace

from django.template.loader import render_to_string
from django.test import SimpleTestCase
from django.utils import translation

from type_one.ingredients.models import Ingredient


class PrecisionTestCase(SimpleTestCase):
    """Issue #50: calculated values are shown with one decimal digit."""

    def render(self, template, context):
        user = SimpleNamespace(
            is_authenticated=True,
            show_bread_units=True,
            show_carbohydrates_today=True,
        )
        with translation.override('en'):
            return render_to_string(template, {'request': SimpleNamespace(user=user), **context})

    def test_ingredients_list(self):
        # values from the screenshot in the issue
        ingredient = Ingredient(
            id=1,
            name='Baked pollock',
            energy_kKkal_per_100g=70,
            protein_per_100g=9.36734693877551,
            fat_per_100g=2.503401360544218,
            carbohydrate_per_100g=2.598639455782313,
        )
        html = self.render('ingredients.html', {'list': [ingredient], 'letters': []})
        for value in ('9.4', '2.5', '2.6'):
            self.assertInHTML(f'<td>{value}</td>', html)

    def test_records_list(self):
        meal = SimpleNamespace(
            get_calories=100.80000000000001,
            quantity=1.0,
            ingredient_unit=SimpleNamespace(
                ingredient=SimpleNamespace(name='Milk'),
                unit=SimpleNamespace(name='gram'),
            ),
        )
        record = SimpleNamespace(
            pk=1,
            bread_units=1.5,
            get_carbs_today=14.399999999999999,
            get_meals=[meal],
        )
        day = SimpleNamespace(year=2025, month=3, day=10)
        html = self.render('records.html', {'records': [record], 'prev_day': day, 'next_day': day})
        self.assertInHTML('<td>1.5</td>', html)
        self.assertInHTML('<td>14.4</td>', html)
        self.assertInHTML('<b>100.8 kkal</b>', html)
