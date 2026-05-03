import shutil
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Manufacturer, Product


TEST_IMAGE_BYTES = (
    b"GIF87a\x01\x00\x01\x00\x80\x00\x00"
    b"\x00\x00\x00\xff\xff\xff!\xf9\x04"
    b"\x01\x00\x00\x00\x00,\x00\x00\x00"
    b"\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
)

TEST_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class ProductApiTests(APITestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEST_MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.mobile_manufacturer = Manufacturer.objects.create(
            name="Apple",
            category="mobile",
        )
        self.laptop_manufacturer = Manufacturer.objects.create(
            name="Dell",
            category="laptop",
        )
        self.product = Product.objects.create(
            name="iPhone Test",
            description="Camera, Battery, Display",
            manufacturer=self.mobile_manufacturer,
            price="999.99",
            stock=12,
            image_src=SimpleUploadedFile(
                "iphone-test.gif",
                TEST_IMAGE_BYTES,
                content_type="image/gif",
            ),
        )

    def test_get_manufacturers_returns_all_records(self):
        response = self.client.get(reverse("all_manufacturer"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        self.assertEqual(response.data[0]["name"], "Apple")

    def test_get_single_manufacturer_returns_expected_record(self):
        response = self.client.get(
            reverse("manufacturer", kwargs={"pk": self.laptop_manufacturer.id})
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Dell")
        self.assertEqual(response.data["category"], "laptop")

    def test_get_categories_returns_distinct_category_dicts(self):
        response = self.client.get(reverse("getCategories"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("categories", response.data)
        self.assertEqual(
            response.data["categories"],
            [{"category": "mobile"}, {"category": "laptop"}],
        )

    def test_get_products_returns_catalog_items(self):
        response = self.client.get(reverse("all_products"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], self.product.name)
        self.assertEqual(response.data[0]["manufacturer"], self.mobile_manufacturer.id)

    def test_get_single_product_returns_expected_fields(self):
        response = self.client.get(reverse("product", kwargs={"pk": self.product.id}))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], self.product.name)
        self.assertEqual(response.data["stock"], self.product.stock)
        self.assertTrue(response.data["image_src"].endswith(".gif"))
