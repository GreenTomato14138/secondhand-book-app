<template>
  <div class="book-detail-container">
    <!-- Loading state -->
    <el-skeleton v-if="loading" :loading="loading" class="loading-skeleton">
      <template #template>
        <div class="skeleton-book-info">
          <el-skeleton-item variant="image" style="width: 240px; height: 360px;" />
          <div style="margin-left: 20px;">
            <el-skeleton-item variant="text" style="width: 500px; height: 40px;" />
            <el-skeleton-item variant="text" style="width: 300px; height: 30px; margin-top: 15px;" />
            <el-skeleton-item variant="text" style="width: 150px; height: 30px; margin-top: 15px;" />
            <el-skeleton-item variant="text" style="width: 200px; height: 30px; margin-top: 15px;" />
            <el-skeleton-item variant="text" style="width: 400px; height: 30px; margin-top: 15px;" />
            <el-skeleton-item variant="text" style="width: 120px; height: 40px; margin-top: 30px;" />
          </div>
        </div>
        <div style="margin-top: 40px;">
          <el-skeleton-item variant="text" style="width: 150px; height: 35px;" />
          <div style="margin-top: 20px;">
            <el-skeleton-item variant="text" style="width: 100%; height: 20px;" />
            <el-skeleton-item variant="text" style="width: 100%; height: 20px; margin-top: 10px;" />
            <el-skeleton-item variant="text" style="width: 80%; height: 20px; margin-top: 10px;" />
          </div>
        </div>
      </template>
    </el-skeleton>

    <!-- Error message -->
    <el-alert 
      v-if="errorMessage" 
      type="error" 
      :title="errorMessage" 
      show-icon 
      style="margin: 20px 0;"
    />

    <!-- Book details (only shown if loaded successfully) -->
    <div v-if="!loading && !errorMessage">
      <!-- Book basic info -->
      <div class="book-info">
        <div class="book-cover">
          <el-image 
            :src="book.cover_url" 
            alt="Book cover" 
            fit="contain"
            :preview-src-list="[book.cover_url]"
          >
            <template #error>
              <div class="image-error">No cover image</div>
            </template>
          </el-image>
        </div>
        
        <div class="book-metadata">
          <h1 class="book-title">{{ book.title }}</h1>
          <p class="book-author"><strong>Author:</strong> {{ book.author }}</p>
          <p class="book-price"><strong>Price:</strong> A${{ book.price.toFixed(2) }}</p>
          <p class="book-subject"><strong>Subject:</strong> 
            <el-tag type="info">{{ book.subject }}</el-tag>
          </p>
          <p class="book-status"><strong>Status:</strong> 
            <el-tag :type="book.status === 'available' ? 'success' : 'danger'">
              {{ book.status === 'available' ? 'Available' : 'Sold' }}
            </el-tag>
          </p>
          <p class="book-contact"><strong>Contact:</strong> {{ book.contact }}</p>
          <p class="book-description" v-if="book.description">
            <strong>Condition:</strong> {{ book.description }}
          </p>
          
          <div class="book-actions">
            <el-button 
              type="primary" 
              icon="el-icon-star" 
              @click="handleCollection"
              :loading="collectionLoading"
              :type="isInCollection ? 'success' : 'primary'"
            >
              {{ isInCollection ? 'In Collection' : 'Add to Collection' }}
            </el-button>
            
            <!-- Delete button (only for book seller) -->
            <el-button 
              v-if="isSeller" 
              type="danger" 
              icon="el-icon-delete" 
              @click="handleDeleteBook"
              :loading="deleteLoading"
              style="margin-left: 10px;"
            >
              Delete Book
            </el-button>
          </div>
        </div>
      </div>

      <!-- Comment section -->
      <div class="comment-section">
        <h2>Comments ({{ comments.length }})</h2>
        
        <!-- Add new comment -->
        <div class="add-comment" v-if="isAuthenticated">
          <el-form 
            ref="commentForm" 
            :model="commentForm" 
            :rules="commentRules"
            label-position="top"
          >
            <el-form-item prop="content">
              <el-input 
                v-model="commentForm.content" 
                type="textarea" 
                rows="3" 
                placeholder="Share your thoughts about this book..."
              />
            </el-form-item>
            <el-form-item>
              <el-button 
                type="primary" 
                @click="submitComment"
                :loading="commentLoading"
              >
                Post Comment
              </el-button>
            </el-form-item>
          </el-form>
        </div>
        
        <el-alert 
          v-if="!isAuthenticated" 
          type="info" 
          title="Please log in to leave a comment" 
          show-icon 
        />
        
        <!-- Comment list -->
        <div class="comment-list" v-if="comments.length > 0">
          <el-timeline>
            <el-timeline-item 
              v-for="(comment, index) in comments" 
              :key="index"
              :timestamp="formatDate(comment.createdAt)"
            >
              <el-card>
                <div class="comment-header">
                  <el-avatar :icon="User" class="comment-avatar" />
                  <span class="comment-username">{{ comment.username }}</span>
                </div>
                <div class="comment-content">{{ comment.content }}</div>
              </el-card>
            </el-timeline-item>
          </el-timeline>
        </div>
        
        <el-empty 
          v-if="comments.length === 0" 
          description="No comments yet"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage, ElMessageBox, ElEmpty, ElTimeline, ElTimelineItem, ElCard, ElAvatar, ElTag, ElImage, ElSkeleton, ElSkeletonItem, ElAlert, ElForm, ElFormItem, ElInput, ElButton } from 'element-plus';
import { User } from '@element-plus/icons-vue';
import { getBookById, deleteBook } from '@/api/bookApi';
import { getCommentsByBookId, addComment } from '@/api/commentApi';
import { addToCollection, removeFromCollection, getUserCollections } from '@/api/collectionApi';
import { useUserStore } from '@/store/userStore';

// Router and route parameters
const route = useRoute();
const router = useRouter();
const bookId = route.params.id;  // Get book ID from URL parameter

// State management
const userStore = useUserStore();
const isAuthenticated = computed(() => userStore.isLoggedIn);
const currentUserId = computed(() => userStore.userInfo?._id);

// Data states
const book = ref({});
const comments = ref([]);
const loading = ref(true);
const errorMessage = ref('');

// Loading states for async operations
const collectionLoading = ref(false);
const deleteLoading = ref(false);
const commentLoading = ref(false);

// Comment form
const commentForm = reactive({
  content: ''
});

const commentRules = reactive({
  content: [
    { required: true, message: 'Please enter your comment', trigger: 'blur' },
    { max: 1000, message: 'Comment cannot exceed 1000 characters', trigger: 'blur' }
  ]
});

// Check if current user is the book seller
const isSeller = computed(() => {
  return currentUserId.value && book.value.seller_id === currentUserId.value;
});

// Check if book is in user's collection
const isInCollection = ref(false);
const userCollections = ref([]);

// Format timestamp to readable date
const formatDate = (timestamp) => {
  if (!timestamp) return '';
  const date = new Date(timestamp);
  return date.toLocaleString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
};

// Fetch book details from API
const fetchBookDetails = async () => {
  try {
    loading.value = true;
    const response = await getBookById(bookId);
    book.value = response.data;
    errorMessage.value = '';
  } catch (error) {
    errorMessage.value = error.message || 'Failed to load book details';
    console.error('Error loading book:', error);
  } finally {
    loading.value = false;
  }
};

// Fetch comments for this book
const fetchComments = async () => {
  try {
    const response = await getCommentsByBookId(bookId);
    comments.value = response.data;
  } catch (error) {
    ElMessage.error('Failed to load comments: ' + (error.message || 'Unknown error'));
    console.error('Error loading comments:', error);
  }
};

// Fetch user's collections to check if book is collected
const fetchUserCollections = async () => {
  if (!isAuthenticated.value) return;
  
  try {
    const response = await getUserCollections();
    userCollections.value = response.data;
    
    // Check if current book is in collections
    isInCollection.value = userCollections.value.some(
      item => item.book_id === bookId
    );
  } catch (error) {
    console.error('Error loading collections:', error);
  }
};

// Handle add/remove from collection
const handleCollection = async () => {
  if (!isAuthenticated.value) {
    ElMessage.warning('Please log in to add books to your collection');
    router.push('/login');
    return;
  }
  
  try {
    collectionLoading.value = true;
    
    if (isInCollection.value) {
      // Remove from collection
      await removeFromCollection(bookId);
      isInCollection.value = false;
      ElMessage.success('Book removed from collection');
    } else {
      // Add to collection
      await addToCollection(bookId);
      isInCollection.value = true;
      ElMessage.success('Book added to collection');
    }
  } catch (error) {
    ElMessage.error('Operation failed: ' + (error.message || 'Unknown error'));
    console.error('Collection error:', error);
  } finally {
    collectionLoading.value = false;
  }
};

// Handle book deletion (only for sellers)
const handleDeleteBook = async () => {
  try {
    const confirmation = await ElMessageBox.confirm(
      'Are you sure you want to delete this book? This action cannot be undone.',
      'Confirm Deletion',
      {
        confirmButtonText: 'Delete',
        cancelButtonText: 'Cancel',
        type: 'warning'
      }
    );
    
    if (confirmation === 'confirm') {
      deleteLoading.value = true;
      await deleteBook(bookId);
      ElMessage.success('Book deleted successfully');
      router.push('/');  // Redirect to homepage after deletion
    }
  } catch (error) {
    if (error !== 'cancel') {  // Ignore if user cancels
      ElMessage.error('Deletion failed: ' + (error.message || 'Unknown error'));
      console.error('Deletion error:', error);
    }
  } finally {
    deleteLoading.value = false;
  }
};

// Submit new comment
const submitComment = async () => {
  if (!isAuthenticated.value) {
    ElMessage.warning('Please log in to post comments');
    router.push('/login');
    return;
  }
  
  try {
    commentLoading.value = true;
    const response = await addComment(bookId, {
      content: commentForm.content
    });
    
    // Add new comment to list
    comments.value.unshift(response.data);
    commentForm.content = '';  // Clear form
    ElMessage.success('Comment posted successfully');
  } catch (error) {
    ElMessage.error('Failed to post comment: ' + (error.message || 'Unknown error'));
    console.error('Comment error:', error);
  } finally {
    commentLoading.value = false;
  }
};

// Initialize data on component mount
onMounted(async () => {
  await fetchBookDetails();
  if (!errorMessage.value) {  // Only load comments if book loaded successfully
    await fetchComments();
  }
  await fetchUserCollections();
});
</script>

<style scoped>
.book-detail-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.loading-skeleton {
  padding: 20px;
}

.skeleton-book-info {
  display: flex;
}

.book-info {
  display: flex;
  margin-bottom: 40px;
  padding-bottom: 20px;
  border-bottom: 1px solid #eee;
}

.book-cover {
  width: 240px;
  height: 360px;
  flex-shrink: 0;
}

.book-cover img {
  width: 100%;
  height: 100%;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  border-radius: 4px;
}

.image-error {
  width: 100%;
  height: 100%;
  background-color: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #999;
  border: 1px dashed #ddd;
}

.book-metadata {
  margin-left: 30px;
  flex-grow: 1;
}

.book-title {
  margin: 0 0 20px 0;
  font-size: 28px;
  color: #333;
}

.book-author, .book-price, .book-subject, .book-status, .book-contact, .book-description {
  margin: 10px 0;
  font-size: 16px;
  color: #666;
}

.book-price {
  color: #e53935;
  font-weight: bold;
}

.book-actions {
  margin-top: 30px;
}

.comment-section {
  margin-top: 40px;
}

.comment-section h2 {
  font-size: 22px;
  margin-bottom: 20px;
  color: #333;
  padding-bottom: 10px;
  border-bottom: 2px solid #eee;
}

.add-comment {
  margin-bottom: 30px;
  padding: 20px;
  background-color: #f9f9f9;
  border-radius: 6px;
}

.comment-list {
  margin-top: 20px;
}

.comment-header {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
}

.comment-avatar {
  margin-right: 10px;
}

.comment-username {
  font-weight: 500;
  color: #333;
}

.comment-content {
  color: #666;
  line-height: 1.6;
}

.el-timeline {
  padding-left: 20px;
}

.el-timeline-item {
  margin-bottom: 20px;
}

@media (max-width: 768px) {
  .book-info {
    flex-direction: column;
  }
  
  .book-cover {
    width: 100%;
    max-width: 240px;
    margin: 0 auto 20px;
  }
  
  .book-metadata {
    margin-left: 0;
  }
  
  .book-title {
    font-size: 24px;
  }
}
</style>
    