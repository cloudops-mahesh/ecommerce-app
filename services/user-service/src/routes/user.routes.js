const express = require('express');
const router = express.Router();
const UserController = require('../controllers/user.controller');
const authMiddleware = require('../middleware/auth.middleware');

router.post('/register', UserController.register.bind(UserController));
router.post('/login', UserController.login.bind(UserController));
router.get('/profile', authMiddleware, UserController.getProfile.bind(UserController));
router.post('/logout', authMiddleware, UserController.logout.bind(UserController));

module.exports = router;
