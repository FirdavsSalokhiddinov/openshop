import React, { useState, useEffect } from 'react';
import Carousel from '../components/carousel';
import { Row, Col, Button } from 'react-bootstrap';
import Console from '../components/console';
import { apiUrl, mediaUrl } from '../lib/api';

const Home = () => {
    const [mobileProducts, setMobileProducts] = useState([]);
    const [laptopProducts, setLaptopProducts] = useState([]);
    const [tabletProducts, setTabletProducts] = useState([]);

    const fetchProductsByCategory = async () => {
        try {
            const [productsResponse, manufacturersResponse] = await Promise.all([
                fetch(apiUrl('/api/products/')),
                fetch(apiUrl('/api/manufacturers/')),
            ]);

            if (!productsResponse.ok || !manufacturersResponse.ok) {
                throw new Error('Failed to fetch storefront data');
            }

            const [products, manufacturers] = await Promise.all([
                productsResponse.json(),
                manufacturersResponse.json(),
            ]);

            const manufacturerMap = new Map(
                manufacturers.map((manufacturer) => [manufacturer.id, manufacturer.category])
            );

            const productsByCategory = products.reduce((accumulator, product) => {
                const category = manufacturerMap.get(product.manufacturer);
                if (!category) {
                    return accumulator;
                }

                if (!accumulator[category]) {
                    accumulator[category] = [];
                }

                accumulator[category].push(product);
                return accumulator;
            }, {});

            setMobileProducts((productsByCategory.mobile || []).slice(0, 4));
            setLaptopProducts((productsByCategory.laptop || []).slice(0, 4));
            setTabletProducts((productsByCategory.tablet || []).slice(0, 4));
        } catch (error) {
            console.error('Error fetching storefront data:', error);
        }
    };

    useEffect(() => {
        fetchProductsByCategory();
    }, []);

    const renderProductSection = (title, products) => (
        <section className="goods container my-4">
            <div className="d-flex justify-content-between align-items-center mb-4">
                <h3 className="title text-left mb-0" style={{ fontSize: '1.5rem', color: '#666' }}>
                    {title}
                </h3>
            </div>
            <Row className="goods_list d-flex justify-content-center">
                {products.length > 0 ? (
                    products.map((product) => (
                        <Col xs={12} sm={6} md={4} lg={3} className="mb-4 text-center" key={product.id}>
                            <article className="goods-card">
                                <div className="goods-card__img">
                                    <img
                                        src={mediaUrl(product.image_src)}
                                        alt={product.name}
                                        className="img-fluid"
                                        style={{
                                            maxWidth: '225px',
                                            minHeight: '200px',
                                            maxHeight: '200px',
                                        }}
                                    />
                                </div>
                                <div className="goods-card__content">
                                    <h4 style={{ fontSize: '1rem', color: '#555' }}>{product.name}</h4>
                                    <p style={{ fontSize: '0.9rem', color: '#777' }}>{product.price}$</p>
                                </div>
                                <a className="goods-card__btn" href={`/productdetail/${product.id}`}>
                                    <Button variant="dark" className="w-100">
                                        Buy
                                    </Button>
                                </a>
                            </article>
                        </Col>
                    ))
                ) : (
                    <p>No products available.</p>
                )}
            </Row>
        </section>
    );

    return (
        <div>
            <Carousel />
            {renderProductSection('Mobile Products', mobileProducts)}
            {renderProductSection('Laptop Products', laptopProducts)}
            <Console/>
            {renderProductSection('Tablet Products', tabletProducts)}
        </div>
    );
};

export default Home;
