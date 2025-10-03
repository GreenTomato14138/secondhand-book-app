<template>
  <div class="publish-container">
    <el-page-header content="Publish Secondhand Book" />
    <el-form 
      ref="publishForm" 
      :model="form" 
      :rules="rules" 
      class="publish-form"
      label-width="120px"
    >
      <!-- Book Cover Upload -->
      <el-form-item label="Book Cover">
        <el-upload
          class="upload-cover"
          :action="uploadUrl"
          :on-success="handleCoverSuccess"
          :before-upload="beforeCoverUpload"
          :file-list="fileList"
          list-type="picture-card"
          limit="1"
        >
          <i class="el-icon-plus" />
        </el-upload>
        <el-alert 
          v-if="!form.cover_url" 
          type="warning" 
          title="Please upload a cover image (JPG/PNG format, maximum 10MB)" 
          style="margin-top: 10px;"
        />
      </el-form-item>

      <!-- Book Information Form -->
      <el-form-item label="Book Title" prop="title">
        <el-input v-model="form.title" placeholder="Enter the full title of the book" />
      </el-form-item>
      <el-form-item label="Author" prop="author">
        <el-input v-model="form.author" placeholder="Enter the author's name (e.g., J.K. Rowling)" />
      </el-form-item>
      <el-form-item label="Price (AUD)" prop="price">
        <el-input 
          v-model="form.price" 
          type="number" 
          placeholder="Enter price (e.g., 15.99, non-negative)" 
        />
      </el-form-item>
      <el-form-item label="Subject" prop="subject">
        <el-select v-model="form.subject" placeholder="Select a subject category">
          <el-option label="Computer Science" value="Computer Science" />
          <el-option label="Literature" value="Literature" />
          <el-option label="Economics" value="Economics" />
          <el-option label="History" value="History" />
          <el-option label="Others" value="Others" />
        </el-select>
      </el-form-item>
      <el-form-item label="Contact Info" prop="contact">
        <el-input 
          v-model="form.contact" 
          placeholder="Enter phone number or email (for buyer communication)" 
        />
      </el-form-item>
      <el-form-item label="Book Condition">
        <el-input 
          v-model="form.description" 
          type="textarea" 
          rows="4" 
          placeholder="Optional: Describe the book's condition (e.g., 'Like new, no notes or highlights')"
        />
      </el-form-item>

      <!-- Submit & Reset Buttons -->
      <el-form-item>
        <el-button type="primary" @click="handlePublish">Publish Book</el-button>
        <el-button @click="handleReset" style="margin-left: 10px;">Reset Form</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue';
import { ElMessage, ElPageHeader, ElAlert, ElForm, ElFormItem, ElInput, ElSelect, ElOption, ElUpload, ElButton } from 'element-plus';
import { useRouter } from 'vue-router';
import { publishBook } from '@/api/bookApi';  // Import API service

// Initialize router
const router = useRouter();

// Form data (bound to UI inputs)
const form = reactive({
  title: '',
  author: '',
  price: 0,
  subject: '',
  contact: '',
  description: '',
  cover_url: ''  // Will be populated after successful image upload
});

// Form validation rules
const rules = reactive({
  title: [{ required: true, message: 'Please enter the book title', trigger: 'blur' }],
  author: [{ required: true, message: 'Please enter the author\'s name', trigger: 'blur' }],
  price: [
    { required: true, message: 'Please enter a price', trigger: 'blur' },
    { type: 'number', min: 0, message: 'Price cannot be negative', trigger: 'blur' }
  ],
  subject: [{ required: true, message: 'Please select a subject category', trigger: 'change' }],
  contact: [{ required: true, message: 'Please enter contact information', trigger: 'blur' }]
});

// Image upload configuration
const fileList = ref([]);
const uploadUrl = '/api/books/upload-cover';  // Backend endpoint for cover upload

// Validate file before upload (format + size)
const beforeCoverUpload = (file) => {
  const isImage = file.type === 'image/jpeg' || file.type === 'image/png';
  const isLt10M = file.size / 1024 / 1024 < 10;  // 10MB limit

  if (!isImage) ElMessage.error('Only JPG and PNG image formats are supported!');
  if (!isLt10M) ElMessage.error('Cover image size cannot exceed 10MB!');
  
  return isImage && isLt10M;  // Allow upload only if both conditions are met
};

// Handle successful image upload
const handleCoverSuccess = (response) => {
  form.cover_url = response.data.cover_url;  // Get URL from backend response
  ElMessage.success('Cover image uploaded successfully!');
};

// Reference to the form (for validation/reset)
const publishForm = ref(null);

// Publish book to backend
const handlePublish = async () => {
  // Validate form before submission
  const isValid = await publishForm.value.validate();
  if (!isValid) return;

  try {
    // Call API to publish book
    await publishBook(form);
    ElMessage.success('Book published successfully! Redirecting to homepage...');
    // Redirect to homepage after success
    router.push('/');
  } catch (error) {
    // Show error message if publish fails
    ElMessage.error(`Publishing failed: ${error.message || 'An unknown error occurred'}`);
  }
};

// Reset form to initial state
const handleReset = () => {
  publishForm.value.resetFields();  // Reset form validation and inputs
  fileList.value = [];  // Clear uploaded files
  form.cover_url = '';  // Clear cover URL
};
</script>

<style scoped>
.publish-container {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;  /* Center container horizontally */
}
.publish-form {
  margin-top: 20px;
  background-color: #ffffff;
  padding: 24px;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);  /* Soft shadow for depth */
}
.upload-cover {
  margin-bottom: 16px;
}
</style>