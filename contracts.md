# Milan Readymades - Full Stack Implementation Contracts

## API Contracts

### Authentication APIs
- `POST /api/owner/login` - Owner login (username/password) → Returns JWT token
- `POST /api/owner/change-credentials` - Update owner credentials (requires auth)

### Product Management APIs (Owner - Requires Auth)
- `POST /api/products` - Create new product with images, colors, sizes, fabric, price
- `GET /api/products` - Get all products (for owner backend)
- `GET /api/products/:id` - Get single product details
- `PUT /api/products/:id` - Update existing product
- `DELETE /api/products/:id` - Delete product
- `POST /api/products/:id/detect-color` - AI color detection from image
- `POST /api/products/:id/change-color` - Generate color-changed image

### Public APIs (Customer)
- `GET /api/products/public` - Get all products (filtered by category/subcategory)
- `GET /api/products/public/:id` - Get single product detail
- `GET /api/reviews` - Get all reviews
- `POST /api/reviews` - Add new review
- `PUT /api/reviews/:id` - Update review (owner only)
- `DELETE /api/reviews/:id` - Delete review (owner only)
- `POST /api/feedback` - Submit feedback (sends to WhatsApp)
- `POST /api/cart/enquire` - Send cart enquiry to WhatsApp

## Data Models

### Product Schema
```javascript
{
  id: string,
  name: string,
  shortDescription: string,
  fabric: string,
  primaryColor: string,
  availableColors: [string],
  availableSizes: [string],
  price: number,
  images: [{ url: string, isPrimary: boolean }],
  category: string, // men, women, kids, accessories
  subcategory: string,
  detailedDescription: string (auto-generated),
  createdAt: date,
  updatedAt: date
}
```

### Review Schema
```javascript
{
  id: string,
  customerName: string,
  review: string,
  createdAt: date,
  isApproved: boolean
}
```

## Frontend Implementation

### New Pages
1. **LoginPage** - Owner login page
2. **OwnerDashboard** - Product management dashboard
3. **AddProductPage** - Multi-step product addition flow
4. **EditProductPage** - Edit existing product
5. **CartPage** - Customer cart with WhatsApp enquiry
6. **FeedbackPage** - Feedback form
7. **GetInTouchPage** - Separate contact page
8. **ReviewsPage** - Enhanced with add review option

### Navigation Changes
- Add menu icon (3 dots) at top right
- Menu items: About Us, My Cart, Give Feedback, Log In
- Bottom navigation: Get in Touch | About Us | Customer Reviews

### Cart Functionality
- Store cart items in localStorage
- Show selected items with image, price, size, color
- Checkbox selection for WhatsApp enquiry
- Format WhatsApp message with product details

### Product Flow
1. Customer selects category → subcategory
2. Sees product images with name, short description, price
3. Clicks image → sees full details (sizes, colors, detailed description)
4. Selects size & color → Add to Cart
5. Cart shows preview → Select items → Enquire on WhatsApp

## Backend Integration

### Owner Product Addition Flow
1. Upload 2+ images (stored in `/app/backend/uploads/`)
2. Select fabric from dropdown (or add new)
3. AI detects primary color from main image
4. Owner confirms or changes color
5. Select multiple available colors
6. Select multiple sizes
7. Enter item name + short description (mandatory)
8. Set price (slider + text input)
9. Preview all selections with edit options
10. Submit → Publish to frontend & backend

### AI Color Detection & Change
- Use Emergent LLM with vision for color detection
- Use image processing library for color changes
- Show live preview of color-changed dress

### WhatsApp Integration
- Feedback: Format message with customer name + feedback
- Cart Enquiry: Format message with product details (image, name, size, color, price)
- Send to: +91 80721 53196

## Implementation Steps

### Phase 1: Backend Setup
1. ✅ Set up authentication with JWT
2. ✅ Create Product model and APIs
3. ✅ Create Review model and APIs
4. ✅ Integrate AI color detection
5. ✅ Set up image upload handling
6. ✅ Implement WhatsApp message formatting

### Phase 2: Frontend - Owner Dashboard
1. Create Login page with authentication
2. Create Owner Dashboard with product list
3. Implement Add Product flow (multi-step)
4. Implement Edit Product functionality
5. Add Review management

### Phase 3: Frontend - Customer Experience
1. Reorganize HomePage (Fresh Arrivals at top)
2. Add navigation menu (3 dots)
3. Create Cart page with WhatsApp integration
4. Create Feedback page
5. Create GetInTouch page
6. Enhance ReviewsPage with add review
7. Update ProductDetailPage with size/color selection
8. Update ProductsPage to show name, description, price

### Phase 4: Integration & Testing
1. Replace mock data with API calls
2. Test product addition flow
3. Test cart & WhatsApp enquiry
4. Test feedback submission
5. Test review management
6. Verify all navigation flows

## Notes
- All color changes done using AI service (Emergent LLM key)
- Images stored in local storage: `/app/backend/uploads/`
- Owner default credentials: username: `owner`, password: `milan2025` (can be changed)
- Contact details extracted from existing Footer component
