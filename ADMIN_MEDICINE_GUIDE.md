# বক্কর ফার্মেসি - Admin Panel Medicine Management Guide

## 🔧 Admin Panel এ Medicine Management System

### 📋 বিশেষ সুবিধাসমূহ:

**✅ Enhanced Admin Interface:**
- সহজ search এবং filtering
- Bulk actions (multiple medicines এক সাথে manage করা)
- Custom actions (Active/Inactive, Featured marking)
- Better display of medicine information

**✅ Management Commands:**
- Easy medicine database management
- Clear existing medicines 
- Add new sample medicines

---

## 🚀 কীভাবে ব্যবহার করবেন:

### 1️⃣ **Admin Panel এ Login করুন**
```
URL: http://127.0.0.1:8000/admin/
Username: admin
Password: admin123
```

### 2️⃣ **Existing Medicines Clear করুন**
Terminal এ command run করুন:
```bash
# সব medicines clear করুন (categories রেখে দিন)
python manage.py clear_medicines --confirm --keep-categories

# সব medicines এবং categories clear করুন  
python manage.py clear_medicines --confirm
```

### 3️⃣ **নতুন Sample Medicines Add করুন**
```bash
# কিছু basic sample medicines add করুন
python manage.py add_custom_medicines --sample
```

### 4️⃣ **Admin Panel থেকে Medicine Management**

**Products Section এ গিয়ে:**

**🔍 Search & Filter:**
- Medicine name, brand, SKU দিয়ে search করুন
- Category, Status, Featured status দিয়ে filter করুন
- Date range filter করুন

**📝 Bulk Actions:**
- Multiple medicines select করুন
- Actions dropdown থেকে choose করুন:
  - `নির্বাচিত ঔষধগুলো সক্রিয় করুন`
  - `নির্বাচিত ঔষধগুলো নিষ্ক্রিয় করুন`
  - `নির্বাচিত ঔষধগুলো ফিচার্ড করুন`
  - `নির্বাচিত ঔষধগুলো মুছে ফেলুন`

**✏️ Individual Medicine Edit:**
- Medicine name click করে detail edit করুন
- Inline editing: Status, Featured, Stock quantity
- Price, Description, Images সব edit করা যাবে

**➕ Add New Medicine:**
- "Add Product" button click করুন
- সব required fields fill করুন:
  - Name (নাম)
  - Category (বিভাগ)
  - Brand (ব্র্যান্ড)
  - Price (দাম)
  - Stock Quantity (স্টক)
  - Description (বর্ণনা)
  - Composition (উপাদান)
  - Usage Instructions (ব্যবহারের নিয়ম)

---

## 🎯 Medicine Field Details:

**📌 Required Fields:**
- **Name**: Medicine এর নাম (বাংলা/ইংরেজি)
- **Category**: কোন ধরনের ঔষধ  
- **Price**: দাম (টাকায়)
- **Stock Quantity**: কতটি stock আছে

**📌 Optional Fields:**
- **Brand**: কোম্পানির নাম
- **SKU**: Product code (auto-generated)
- **Description**: ঔষধের বর্ণনা
- **Composition**: কী কী উপাদান আছে
- **Usage Instructions**: কীভাবে খেতে হবে
- **Discount Percentage**: ছাড়ের পরিমাণ
- **Prescription Required**: প্রেসক্রিপশন লাগবে কিনা
- **Featured**: হোমপেজে দেখাবে কিনা
- **Image**: ঔষধের ছবি

---

## 💡 Best Practices:

**✅ Medicine নাম দেওয়ার নিয়ম:**
- পরিষ্কার ও সঠিকভাবে লিখুন
- Strength mention করুন (যেমন: নাপা ৫০০ মিগ্রা)
- Brand name আলাদা field এ দিন

**✅ Category Management:**
- Proper category assign করুন
- নতুন category প্রয়োজনে তৈরি করুন

**✅ Stock Management:**
- Stock quantity regularly update করুন
- Low stock threshold set করুন
- Out of stock medicines inactive করুন

**✅ Pricing:**
- Competitive price রাখুন
- Discount percentage ব্যবহার করুন offers এর জন্য

---

## 🔄 Quick Commands Reference:

```bash
# Database পরিষ্কার করুন
python manage.py clear_medicines --confirm

# Sample data add করুন  
python manage.py add_custom_medicines --sample

# Admin user তৈরি করুন
python manage.py createsuperuser

# Server চালু করুন
python manage.py runserver
```

---

## 🎉 Summary:

এখন আপনি সহজেই:
- ✅ পুরানো সব medicine delete করতে পারবেন
- ✅ নতুন medicine add করতে পারবেন  
- ✅ Medicine details (price, stock, description) edit করতে পারবেন
- ✅ Bulk operations করতে পারবেন
- ✅ Professional admin interface ব্যবহার করতে পারবেন

**Admin Panel URL:** http://127.0.0.1:8000/admin/products/product/

Happy Medicine Management! 🏥✨