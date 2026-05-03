# OpenShop

OpenShop is a full-stack e-commerce demo with a React frontend and a Django REST backend. It includes product browsing, product detail pages, cart and checkout screens, JWT-based authentication, and an admin panel for managing catalog data.

The repository is organized with separate app folders:

- `frontend/` - Vite + React storefront
- `backend/` - Django + Django REST Framework API
- `readme_imgs/` - screenshots used in this README

## Stack

- Frontend: React, Vite, React Router, React Bootstrap
- Backend: Django, Django REST Framework, Simple JWT
- Database: SQLite for local development
- Media: local uploaded product images served by Django

## Features

- Browse products by category and manufacturer
- View product details with multiple images
- Add products to cart and review checkout flow
- Register, log in, log out, and fetch the current user
- Manage products and manufacturers from Django admin
- Run everything locally with the frontend already pointed at the local backend

## Screenshots

### Home

![Home page](readme_imgs/home.png)

### Featured Products

![Featured products on home](readme_imgs/featured_products_home.png)

### Sale and Product Rows

![Sale and featured products](readme_imgs/sale%20and%20featured%20products.png)

### Product Detail

![Product detail page](readme_imgs/product%20detail.png)

### Cart

![Cart page](readme_imgs/cart.png)

### Checkout

![Checkout page](readme_imgs/checkout.png)

### Login

![Login page](readme_imgs/login.png)

### Register

![Create an account page](readme_imgs/create%20an%20account.png)

### Admin

![Admin page](readme_imgs/admin.png)

## Project Setup

### 1. Clone or open the project

From the project root:

```bash
cd /home/francue/Desktop/oldprojects/openshop
```

### 2. Set up the backend

Create and activate a virtual environment, then install the Python dependencies:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run migrations:

```bash
python manage.py migrate
```

Start the Django backend:

```bash
python manage.py runserver
```

The backend runs locally at `http://127.0.0.1:8000`.

### 3. Set up the frontend

Open a second terminal:

```bash
cd /home/francue/Desktop/oldprojects/openshop/frontend
npm install
npm run dev
```

The frontend runs locally at `http://127.0.0.1:5173`.

## Local Development Notes

- The frontend already defaults to the local backend URL: `http://127.0.0.1:8000`
- If you ever want to override it, create a frontend env variable:

```bash
VITE_API_BASE_URL=http://127.0.0.1:8000
```

- The SQLite database is currently empty on purpose
- If you want demo catalog data again, you can run the optional seed script:

```bash
cd /home/francue/Desktop/oldprojects/openshop/backend
source .venv/bin/activate
python scripts/seed_catalog.py
```

## Admin Access

To create an admin user locally:

```bash
cd /home/francue/Desktop/oldprojects/openshop/backend
source .venv/bin/activate
python manage.py createsuperuser
```

Then open:

```text
http://127.0.0.1:8000/admin/
```

## Run Tests

The backend test suite covers authentication and catalog API endpoints.

From the `backend/` folder:

```bash
source .venv/bin/activate
python manage.py test
```
