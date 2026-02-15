const express = require('express');
const router = express.Router();
const ProductController = require('../controllers/product.controller');
const authMiddleware = require('../middleware/auth.middleware');

router.get('/', ProductController.getAllProducts.bind(ProductController));
router.get('/categories', ProductController.getCategories.bind(ProductController));
router.get('/:id', ProductController.getProductById.bind(ProductController));
router.post('/', authMiddleware, ProductController.createProduct.bind(ProductController));

module.exports = router;
