import React, { useState, useEffect } from 'react';
import { Row, Col, Button } from 'react-bootstrap';
import { apiUrl, mediaUrl } from '../lib/api';

const ConsoleProduct = () => {
    const [consoleProduct, setConsoleProduct] = useState(null);

    const getConsoleProduct = async () => {
        try {
            const response = await fetch(apiUrl('/api/products/'));
            if (!response.ok) {
                throw new Error('Failed to fetch featured product');
            }
            const data = await response.json();
            const featuredProduct = [...data].sort((a, b) => Number(b.price) - Number(a.price))[0];
            setConsoleProduct(featuredProduct ?? null);
        } catch (error) {
            console.error('Error fetching featured product:', error);
        }
    };

    useEffect(() => {
        getConsoleProduct();
    }, []);

    const styles = {
        container: {
            backgroundColor: '#f8f9fa',
            borderRadius: '10px',
            padding: '20px',
            margin: '20px auto',
            maxWidth: '800px',
            boxShadow: '0 4px 10px rgba(0, 0, 0, 0.1)',
        },
        image: {
            borderRadius: '8px',
            width: '100%',
            height: 'auto',
            boxShadow: '0px 4px 10px rgba(0, 0, 0, 0.1)',
        },
        text: {
            padding: '20px',
            textAlign: 'center',
        },
        title: {
            fontSize: '2rem',
            color: '#333',
            fontWeight: 'bold',
        },
        description: {
            fontSize: '1.2rem',
            color: '#555',
            marginBottom: '20px',
        },
        button: {
            backgroundColor: '#333',
            border: 'none',
            padding: '10px 20px',
            fontSize: '1rem',
            color: '#fff',
            transition: 'background-color 0.3s',
        },
        buttonHover: {
            backgroundColor: '#0056b3',
        },
        loading: {
            textAlign: 'center',
            padding: '50px',
            fontSize: '1.2rem',
            color: '#6c757d',
        },
    };

    return (
        <div style={styles.container}>
            {consoleProduct ? (
                <Row className="align-items-center g-4">
                    <Col md={6}>
                        <img
                            style={styles.image}
                            src={mediaUrl(consoleProduct.image_src)}
                            alt={consoleProduct.name}
                        />
                    </Col>
                    <Col md={6} style={styles.text}>
                        <p style={{ color: '#777', textTransform: 'uppercase', letterSpacing: '0.08em' }}>
                            Featured Product
                        </p>
                        <h2 style={styles.title}>{consoleProduct.name}</h2>
                        <p style={styles.description}>{consoleProduct.price}$</p>
                        <Button
                            variant="primary"
                            size="lg"
                            href={`/productdetail/${consoleProduct.id}`}
                            style={styles.button}
                            onMouseEnter={(e) => (e.target.style.backgroundColor = styles.buttonHover.backgroundColor)}
                            onMouseLeave={(e) => (e.target.style.backgroundColor = styles.button.backgroundColor)}
                        >
                            Buy Now
                        </Button>
                    </Col>
                </Row>
            ) : (
                <div style={styles.loading}>Loading console product...</div>
            )}
        </div>
    );
};

export default ConsoleProduct;
