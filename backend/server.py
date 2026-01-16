from fastapi import FastAPI, APIRouter, HTTPException, Depends, File, UploadFile, Form
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
import jwt
from passlib.context import CryptContext
import base64
from io import BytesIO
from PIL import Image
from emergentintegrations.llm.chat import LlmChat, UserMessage, ImageContent

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Configuration
JWT_SECRET = os.environ.get('JWT_SECRET', 'milan_readymades_secret_key_2025')
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Security
security = HTTPBearer()

# Create the main app
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# OpenAI Configuration
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY', '')

# Predefined color palette (50-100 colors)
COLOR_PALETTE = [
    "Black", "White", "Red", "Blue", "Green", "Yellow", "Orange", "Purple", "Pink", "Brown",
    "Grey", "Navy Blue", "Sky Blue", "Royal Blue", "Turquoise", "Teal", "Mint Green", "Lime Green",
    "Olive Green", "Forest Green", "Maroon", "Burgundy", "Crimson", "Coral", "Salmon", "Peach",
    "Gold", "Silver", "Bronze", "Beige", "Cream", "Ivory", "Tan", "Khaki", "Mustard", "Ochre",
    "Lavender", "Violet", "Indigo", "Mauve", "Magenta", "Fuchsia", "Rose", "Wine", "Rust",
    "Terracotta", "Copper", "Chocolate", "Coffee", "Caramel", "Honey", "Amber", "Charcoal",
    "Slate", "Steel Grey", "Pearl", "Powder Blue", "Baby Pink", "Lemon", "Lilac", "Mint",
    "Aqua", "Cerulean", "Cobalt", "Sapphire", "Periwinkle", "Emerald", "Jade", "Seafoam",
    "Olive", "Chartreuse", "Pear", "Pistachio", "Raspberry", "Cherry", "Strawberry", "Watermelon",
    "Plum", "Eggplant", "Grape", "Mulberry", "Orchid", "Carnation", "Blush", "Champagne",
    "Taupe", "Sand", "Latte", "Mocha", "Espresso", "Cinnamon", "Ginger", "Nutmeg", "Ash",
    "Smoke", "Graphite", "Onyx", "Jet Black", "Snow White", "Off-White", "Ecru"
]

# Fabric options
FABRIC_OPTIONS = [
    "Cotton", "Silk", "Synthetic", "Nylon", "Wool", "Georgette", "Jeans", "Linen",
    "Polyester", "Rayon", "Chiffon", "Velvet", "Satin", "Crepe", "Lycra", "Denim",
    "Canvas", "Khadi", "Muslin", "Organza", "Net", "Brocade", "Chanderi"
]

# Size options
SIZE_OPTIONS_LETTERS = ["XS", "S", "M", "L", "XL", "XXL", "XXXL"]
SIZE_OPTIONS_NUMBERS = ["24", "26", "28", "30", "32", "34", "36", "38", "40", "42", "44", "46", "48"]
SIZE_OPTIONS_KIDS = ["0-1Y", "1-2Y", "2-3Y", "3-4Y", "4-5Y", "5-6Y", "6-7Y", "7-8Y", "8-9Y", "9-10Y", "10-11Y", "11-12Y", "12-13Y", "13-14Y", "14-15Y"]

# Kids Age Groups (broader ranges)
AGE_GROUPS = ["0-3", "3-6", "6-9", "9-12", "12-15"]

# ==================== MODELS ====================

class OwnerLogin(BaseModel):
    username: str
    password: str

class OwnerResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ProductImage(BaseModel):
    url: str
    is_primary: bool = False

class Product(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    short_description: str = ""
    category: str  # men, women, kids, accessories
    subcategory: str  # traditional, shirts, pants, etc.
    gender: Optional[str] = None  # For kids: boy/girl
    age_group: Optional[str] = None  # For kids: 0-3, 4-7, 8-11, 12-15
    images: List[ProductImage] = []
    fabric: str
    primary_color: str
    available_colors: List[str] = []
    sizes: List[str] = []
    price: float = 0.0
    description: Optional[str] = None
    is_new_arrival: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ProductCreate(BaseModel):
    name: str
    short_description: str = ""
    category: str
    subcategory: str
    gender: Optional[str] = None
    age_group: Optional[str] = None
    fabric: str
    primary_color: str
    available_colors: List[str] = []
    sizes: List[str] = []
    price: float = 0.0
    description: Optional[str] = None
    is_new_arrival: bool = False

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    short_description: Optional[str] = None
    fabric: Optional[str] = None
    primary_color: Optional[str] = None
    available_colors: Optional[List[str]] = None
    sizes: Optional[str] = None
    price: Optional[float] = None
    description: Optional[str] = None
    is_new_arrival: Optional[bool] = None

class ColorDetectionResponse(BaseModel):
    primary_color: str
    suggested_colors: List[str]

class Review(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    rating: int
    date: str
    review: str
    location: str

class ReviewCreate(BaseModel):
    name: str
    rating: int
    review: str
    location: str

class ReviewUpdate(BaseModel):
    name: Optional[str] = None
    rating: Optional[int] = None
    review: Optional[str] = None
    location: Optional[str] = None

class PublicReviewCreate(BaseModel):
    name: str
    review: str

class FeedbackSubmit(BaseModel):
    name: str
    message: str

class CartEnquiry(BaseModel):
    items: List[dict]

# ==================== HELPER FUNCTIONS ====================

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        return username
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

async def detect_color_from_image(image_base64: str) -> dict:
    """Detect primary color from image using OpenAI Vision"""
    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"color-detection-{uuid.uuid4()}",
            system_message="You are a color detection expert. Analyze clothing images and identify the primary/dominant color accurately. Respond with just the color name."
        ).with_model("openai", "gpt-5.2")
        
        image_content = ImageContent(image_base64=image_base64)
        
        message = UserMessage(
            text=f"What is the primary/dominant color of the clothing item in this image? Choose from these colors: {', '.join(COLOR_PALETTE)}. Respond with ONLY the color name, nothing else.",
            file_contents=[image_content]
        )
        
        response = await chat.send_message(message)
        detected_color = response.strip()
        
        # Find closest match in palette
        for color in COLOR_PALETTE:
            if color.lower() in detected_color.lower():
                return {"primary_color": color, "suggested_colors": COLOR_PALETTE}
        
        return {"primary_color": detected_color, "suggested_colors": COLOR_PALETTE}
    except Exception as e:
        logging.error(f"Color detection error: {str(e)}")
        return {"primary_color": "Unknown", "suggested_colors": COLOR_PALETTE}

# ==================== AUTHENTICATION ROUTES ====================

@api_router.post("/owner/login", response_model=OwnerResponse)
async def owner_login(credentials: OwnerLogin):
    """Owner login endpoint"""
    # Hardcoded owner credentials
    OWNER_USERNAME = "owner@milan"
    OWNER_PASSWORD = "Milan@2025"
    
    if credentials.username != OWNER_USERNAME or credentials.password != OWNER_PASSWORD:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    access_token = create_access_token(data={"sub": credentials.username})
    return OwnerResponse(access_token=access_token)

@api_router.get("/owner/verify")
async def verify_owner(username: str = Depends(verify_token)):
    """Verify owner token"""
    return {"username": username, "authenticated": True}

# ==================== PRODUCT ROUTES ====================

@api_router.get("/products", response_model=List[Product])
async def get_all_products(
    category: Optional[str] = None,
    subcategory: Optional[str] = None,
    gender: Optional[str] = None,
    age_group: Optional[str] = None,
    is_new_arrival: Optional[bool] = None
):
    """Get all products with optional filters"""
    query = {}
    if category:
        query["category"] = category
    if subcategory:
        query["subcategory"] = subcategory
    if gender:
        query["gender"] = gender
    if age_group:
        query["age_group"] = age_group
    if is_new_arrival is not None:
        query["is_new_arrival"] = is_new_arrival
    
    products = await db.products.find(query, {"_id": 0}).to_list(1000)
    return products

@api_router.get("/products/{product_id}", response_model=Product)
async def get_product(product_id: str):
    """Get a single product by ID"""
    product = await db.products.find_one({"id": product_id}, {"_id": 0})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@api_router.post("/products", response_model=Product)
async def create_product(product: ProductCreate, username: str = Depends(verify_token)):
    """Create a new product (Owner only)"""
    product_dict = product.model_dump()
    product_obj = Product(**product_dict)
    
    doc = product_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    doc['updated_at'] = doc['updated_at'].isoformat()
    
    await db.products.insert_one(doc)
    return product_obj

@api_router.put("/products/{product_id}", response_model=Product)
async def update_product(product_id: str, updates: ProductUpdate, username: str = Depends(verify_token)):
    """Update a product (Owner only)"""
    existing_product = await db.products.find_one({"id": product_id}, {"_id": 0})
    if not existing_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    update_data = {k: v for k, v in updates.model_dump().items() if v is not None}
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    await db.products.update_one({"id": product_id}, {"$set": update_data})
    
    updated_product = await db.products.find_one({"id": product_id}, {"_id": 0})
    return updated_product

@api_router.delete("/products/{product_id}")
async def delete_product(product_id: str, username: str = Depends(verify_token)):
    """Delete a product (Owner only)"""
    result = await db.products.delete_one({"id": product_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted successfully"}

# ==================== IMAGE UPLOAD ROUTES ====================

@api_router.post("/upload-image")
async def upload_image(file: UploadFile = File(...), username: str = Depends(verify_token)):
    """Upload an image and optionally detect color"""
    try:
        # Read image file
        contents = await file.read()
        
        # Convert to base64
        image_base64 = base64.b64encode(contents).decode('utf-8')
        
        # Optionally resize image if too large
        try:
            img = Image.open(BytesIO(contents))
            if img.width > 1024 or img.height > 1024:
                img.thumbnail((1024, 1024))
                buffer = BytesIO()
                img.save(buffer, format=img.format or 'JPEG')
                image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        except Exception as e:
            logging.warning(f"Image resize failed: {str(e)}")
        
        # For now, return the base64 string
        # In production, you'd upload to cloud storage (S3, Cloudinary, etc.)
        return {
            "image_url": f"data:image/{file.content_type.split('/')[-1]};base64,{image_base64}",
            "image_base64": image_base64,
            "filename": file.filename
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image upload failed: {str(e)}")

@api_router.post("/detect-color", response_model=ColorDetectionResponse)
async def detect_color(image_base64: str = Form(...), username: str = Depends(verify_token)):
    """Detect color from base64 image"""
    result = await detect_color_from_image(image_base64)
    return ColorDetectionResponse(**result)

@api_router.post("/products/{product_id}/add-image")
async def add_product_image(
    product_id: str,
    file: UploadFile = File(...),
    is_primary: bool = Form(False),
    username: str = Depends(verify_token)
):
    """Add an image to a product"""
    # Upload image first
    contents = await file.read()
    image_base64 = base64.b64encode(contents).decode('utf-8')
    image_url = f"data:image/{file.content_type.split('/')[-1]};base64,{image_base64}"
    
    # Add to product
    product = await db.products.find_one({"id": product_id}, {"_id": 0})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    new_image = {"url": image_url, "is_primary": is_primary}
    
    await db.products.update_one(
        {"id": product_id},
        {"$push": {"images": new_image}, "$set": {"updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    return {"message": "Image added successfully", "image": new_image}

@api_router.delete("/products/{product_id}/remove-image")
async def remove_product_image(product_id: str, image_url: str = Form(...), username: str = Depends(verify_token)):
    """Remove an image from a product"""
    result = await db.products.update_one(
        {"id": product_id},
        {"$pull": {"images": {"url": image_url}}, "$set": {"updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Product or image not found")
    
    return {"message": "Image removed successfully"}

# ==================== REVIEW ROUTES ====================

@api_router.get("/reviews", response_model=List[Review])
async def get_reviews():
    """Get all reviews"""
    reviews = await db.reviews.find({}, {"_id": 0}).to_list(1000)
    return reviews

@api_router.post("/reviews", response_model=Review)
async def create_review(review: ReviewCreate, username: str = Depends(verify_token)):
    """Create a new review (Owner only)"""
    review_dict = review.model_dump()
    review_obj = Review(**review_dict, date=datetime.now().strftime("%B %Y"))
    
    doc = review_obj.model_dump()
    await db.reviews.insert_one(doc)
    return review_obj

@api_router.put("/reviews/{review_id}", response_model=Review)
async def update_review(review_id: str, updates: ReviewUpdate, username: str = Depends(verify_token)):
    """Update a review (Owner only)"""
    existing_review = await db.reviews.find_one({"id": review_id}, {"_id": 0})
    if not existing_review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    update_data = {k: v for k, v in updates.model_dump().items() if v is not None}
    
    await db.reviews.update_one({"id": review_id}, {"$set": update_data})
    
    updated_review = await db.reviews.find_one({"id": review_id}, {"_id": 0})
    return updated_review

@api_router.delete("/reviews/{review_id}")
async def delete_review(review_id: str, username: str = Depends(verify_token)):
    """Delete a review (Owner only)"""
    result = await db.reviews.delete_one({"id": review_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Review not found")
    return {"message": "Review deleted successfully"}

@api_router.post("/reviews/public")
async def create_public_review(review: PublicReviewCreate):
    """Create a new review (Public - Customer submission)"""
    review_dict = review.model_dump()
    review_obj = Review(
        **review_dict,
        rating=5,
        date=datetime.now().strftime("%B %Y"),
        location="Customer"
    )
    
    doc = review_obj.model_dump()
    await db.reviews.insert_one(doc)
    return {"message": "Thank you for your feedback! Your review has been submitted.", "review": review_obj}

# ==================== FEEDBACK & WHATSAPP ROUTES ====================

@api_router.post("/feedback")
async def submit_feedback(feedback: FeedbackSubmit):
    """Submit feedback - sends to WhatsApp"""
    try:
        # Format WhatsApp message
        phone_number = "918072153196"
        message = f"*FEEDBACK*%0A%0AFrom: {feedback.name}%0A%0AMessage:%0A{feedback.message}"
        whatsapp_url = f"https://wa.me/{phone_number}?text={message}"
        
        # Store feedback in database
        feedback_doc = {
            "id": str(uuid.uuid4()),
            "name": feedback.name,
            "message": feedback.message,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.feedbacks.insert_one(feedback_doc)
        
        return {
            "message": "Your feedback is valuable. Thank you for your time.",
            "whatsapp_url": whatsapp_url
        }
    except Exception as e:
        logging.error(f"Feedback submission error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to submit feedback")

@api_router.post("/cart/enquire")
async def cart_enquiry(enquiry: CartEnquiry):
    """Send cart enquiry to WhatsApp"""
    try:
        phone_number = "918072153196"
        
        # Format message with product details
        message_parts = ["*PRODUCT ENQUIRY*%0A%0A"]
        
        for idx, item in enumerate(enquiry.items, 1):
            message_parts.append(f"*Product {idx}:*%0A")
            message_parts.append(f"Name: {item.get('name', 'N/A')}%0A")
            message_parts.append(f"Price: ₹{item.get('price', 0)}%0A")
            message_parts.append(f"Size: {item.get('selectedSize', 'N/A')}%0A")
            message_parts.append(f"Color: {item.get('selectedColor', 'N/A')}%0A")
            if item.get('short_description'):
                message_parts.append(f"Description: {item.get('short_description')}%0A")
            message_parts.append("%0A")
        
        message_parts.append("Please confirm availability and provide purchase details.")
        
        message = "".join(message_parts)
        whatsapp_url = f"https://wa.me/{phone_number}?text={message}"
        
        # Store enquiry in database
        enquiry_doc = {
            "id": str(uuid.uuid4()),
            "items": enquiry.items,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.enquiries.insert_one(enquiry_doc)
        
        return {
            "message": "Enquiry prepared successfully",
            "whatsapp_url": whatsapp_url
        }
    except Exception as e:
        logging.error(f"Cart enquiry error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to process enquiry")

# ==================== METADATA ROUTES ====================

@api_router.post("/generate-description")
async def generate_description(
    item_name: str = Form(...),
    short_description: str = Form(...),
    category: str = Form(...),
    subcategory: str = Form(...),
    fabric: str = Form(...),
    username: str = Depends(verify_token)
):
    """Generate detailed product description using AI"""
    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"desc-generation-{uuid.uuid4()}",
            system_message="You are a professional fashion copywriter. Generate detailed, engaging product descriptions for clothing items."
        ).with_model("openai", "gpt-5.2")
        
        prompt = f"""Create a detailed product description for an e-commerce clothing store.

Item Name: {item_name}
Short Description: {short_description}
Category: {category}
Subcategory: {subcategory}
Fabric: {fabric}

Generate a compelling 2-3 paragraph description that:
- Highlights the key features and quality
- Describes the fabric characteristics
- Mentions suitable occasions
- Appeals to potential buyers
- Maintains a professional yet warm tone

Keep it concise and engaging."""
        
        message = UserMessage(text=prompt)
        response = await chat.send_message(message)
        
        return {"detailed_description": response.strip()}
    except Exception as e:
        logging.error(f"Description generation error: {str(e)}")
        # Fallback to template-based description
        description = f"{item_name} - {short_description}. This exquisite {subcategory} from our {category} collection is crafted from premium {fabric} fabric. Perfect for any occasion, this piece combines comfort with style. Available in multiple colors and sizes."
        return {"detailed_description": description}

@api_router.get("/metadata/colors")
async def get_colors():
    """Get available colors"""
    return {"colors": COLOR_PALETTE}

@api_router.get("/metadata/fabrics")
async def get_fabrics():
    """Get available fabrics"""
    return {"fabrics": FABRIC_OPTIONS}

@api_router.get("/metadata/sizes")
async def get_sizes():
    """Get available sizes"""
    return {
        "letters": SIZE_OPTIONS_LETTERS,
        "numbers": SIZE_OPTIONS_NUMBERS,
        "kids": SIZE_OPTIONS_KIDS
    }

@api_router.get("/metadata/age-groups")
async def get_age_groups():
    """Get kids age groups"""
    return {"age_groups": AGE_GROUPS}

@api_router.post("/metadata/fabrics")
async def add_custom_fabric(fabric_name: str = Form(...), username: str = Depends(verify_token)):
    """Add a custom fabric to the list"""
    # Check if fabric already exists (case-insensitive)
    existing_fabrics = await db.custom_fabrics.find_one({"name_lower": fabric_name.lower()})
    if existing_fabrics:
        raise HTTPException(status_code=400, detail="Fabric already exists")
    
    fabric_doc = {
        "id": str(uuid.uuid4()),
        "name": fabric_name,
        "name_lower": fabric_name.lower(),
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.custom_fabrics.insert_one(fabric_doc)
    
    return {"message": "Fabric added successfully", "fabric": fabric_name}

@api_router.get("/metadata/all-fabrics")
async def get_all_fabrics():
    """Get all fabrics including custom ones"""
    custom_fabrics = await db.custom_fabrics.find({}, {"_id": 0, "name": 1}).to_list(1000)
    custom_fabric_names = [f["name"] for f in custom_fabrics]
    all_fabrics = FABRIC_OPTIONS + custom_fabric_names
    return {"fabrics": sorted(list(set(all_fabrics)))}

# ==================== ROOT ROUTE ====================

@api_router.get("/")
async def root():
    return {"message": "Milan Readymades API", "version": "2.0"}

# Include the router in the main app
app.include_router(api_router)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
