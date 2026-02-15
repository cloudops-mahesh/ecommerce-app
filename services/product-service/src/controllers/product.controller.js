const ProductModel = require('../models/product.model');
const redisClient = require('../config/redis');

class ProductController {
  async getAllProducts(req, res) {
    try {
      const filters = {
        category: req.query.category,
        search: req.query.search,
        minPrice: req.query.minPrice,
        maxPrice: req.query.maxPrice,
        page: req.query.page || 1,
        limit: req.query.limit || 10
      };

      const cacheKey = `products:${JSON.stringify(filters)}`;
      const cached = await redisClient.get(cacheKey);
      if (cached) {
        return res.json({ success: true, source: 'cache', data: JSON.parse(cached) });
      }

      const products = await ProductModel.findAll(filters);
      await redisClient.setEx(cacheKey, 300, JSON.stringify(products));
      res.json({ success: true, source: 'database', data: products });
    } catch (error) {
      console.error('Get products error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async getProductById(req, res) {
    try {
      const { id } = req.params;
      const cacheKey = `product:${id}`;
      const cached = await redisClient.get(cacheKey);
      if (cached) {
        return res.json({ success: true, source: 'cache', data: JSON.parse(cached) });
      }

      const product = await ProductModel.findById(id);
      if (!product) {
        return res.status(404).json({ success: false, message: 'Product not found' });
      }

      await redisClient.setEx(cacheKey, 600, JSON.stringify(product));
      res.json({ success: true, source: 'database', data: product });
    } catch (error) {
      console.error('Get product error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async createProduct(req, res) {
    try {
      const product = await ProductModel.create(req.body);
      const keys = await redisClient.keys('products:*');
      if (keys.length > 0) await redisClient.del(keys);
      res.status(201).json({ success: true, message: 'Product created', data: product });
    } catch (error) {
      console.error('Create product error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async getCategories(req, res) {
    try {
      const categories = await ProductModel.getCategories();
      res.json({ success: true, data: categories });
    } catch (error) {
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }
}

module.exports = new ProductController();
