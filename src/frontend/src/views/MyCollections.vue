<template>
  <div class="comment-section">
    <!-- Comment count header -->
    <div class="comment-header">
      <h3>Comments ({{ comments.length }})</h3>
      <el-divider />
    </div>

    <!-- Add comment form (only for authenticated users) -->
    <div class="add-comment-form" v-if="isAuthenticated">
      <el-form 
        ref="commentForm" 
        :model="commentForm" 
        :rules="commentRules" 
        label-position="top"
        class="comment-form"
      >
        <el-form-item prop="content">
          <el-input 
            v-model="commentForm.content" 
            type="textarea" 
            rows="3" 
            placeholder="Share your thoughts about this book..."
            :maxlength="1000"
            show-word-limit
          />
        </el-form-item>
        <el-form-item>
          <el-button 
            type="primary" 
            @click="handleSubmitComment"
            :loading="isSubmitting"
          >
            Post Comment
          </el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- Login prompt for unauthenticated users -->
    <el-alert 
      v-if="!isAuthenticated" 
      type="info" 
      title="Please log in to leave a comment" 
      show-icon 
      class="login-prompt"
    />

    <!-- Comment loading state -->
    <el-skeleton 
      v-if="isLoadingComments" 
      :rows="3" 
      class="comment-loading"
    />

    <!-- Error message for comment loading -->
    <el-alert 
      v-if="commentError" 
      type="error" 
      :title="commentError" 
      show-icon 
      class="comment-error"
    />

    <!-- Comment list -->
    <div class="comment-list" v-if="!isLoadingComments && !commentError">
      <el-timeline v-if="comments.length > 0">
        <el-timeline-item 
          v-for="(comment, index) in comments" 
          :key="index"
          :timestamp="formatCommentDate(comment.createdAt)"
          placement="top"
        >
          <el-card class="comment-card">
            <div class="comment-meta">
              <el-avatar :icon="User" class="comment-avatar" />
              <span class="comment-username">{{ comment.username }}</span>
            </div>
            <div class="comment-content">{{ comment.content }}</div>
          </el-card>
        </el-timeline-item>
      </el-timeline>

      <!-- Empty state when no comments -->
      <el-empty 
        v-if="comments.length === 0" 
        description="No comments yet"
        class="empty-comments"
      >
        <template #image>
          <el-empty v-if="isAuthenticated" image="https://picsum.photos/200/120" />
        </template>
      </el-empty>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, defineProps, emit } from 'vue';
import { ElMessage, ElForm, ElFormItem, ElInput, ElButton, ElTimeline, ElTimelineItem, ElCard, ElAvatar, ElAlert, ElSkeleton, ElEmpty } from 'element-plus';
import { User } from '@element-plus/icons-vue';
import { getCommentsByBookId, addComment } from '@/api/commentApi';
import { useUserStore } from '@/store/userStore';

// Define props - requires bookId to fetch comments
const props = defineProps({
  bookId: {
    type: String,
    required: true,
    description: 'ID of the book to load comments for'
  }
});

// State management
const userStore = useUserStore();
const isAuthenticated = ref(userStore.isLoggedIn);

// Comment data
const comments = ref([]);
const isLoadingComments = ref(false);
const commentError = ref('');
const isSubmitting = ref(false);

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

// Format comment date to readable string
const formatCommentDate = (timestamp) => {
  if (!timestamp) return '';
  const date = new Date(timestamp);
  return date.toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
};

// Fetch comments for the book
const fetchComments = async () => {
  try {
    isLoadingComments.value = true;
    commentError.value = '';
    const response = await getCommentsByBookId(props.bookId);
    comments.value = response.data;
  } catch (error) {
    commentError.value = 'Failed to load comments: ' + (error.message || 'Unknown error');
    console.error('Error fetching comments:', error);
  } finally {
    isLoadingComments.value = false;
  }
};

// Submit new comment
const handleSubmitComment = async () => {
  // Validate form
  const commentFormRef = ref(null);
  if (!commentFormRef.value) return;
  
  try {
    await commentFormRef.value.validate();
    isSubmitting.value = true;
    
    // Call API to add comment
    const response = await addComment(props.bookId, {
      content: commentForm.content
    });
    
    // Add new comment to the beginning of the list
    comments.value.unshift(response.data);
    commentForm.content = '';  // Clear form
    ElMessage.success('Comment posted successfully!');
  } catch (error) {
    if (error.name !== 'ValidationError') {  // Ignore validation errors
      ElMessage.error('Failed to post comment: ' + (error.message || 'Unknown error'));
    }
    console.error('Error submitting comment:', error);
  } finally {
    isSubmitting.value = false;
  }
};

// Refresh comments when component mounts or bookId changes
onMounted(() => {
  fetchComments();
});

// Watch for bookId changes to reload comments
watch(() => props.bookId, () => {
  fetchComments();
});
</script>

<style scoped>
.comment-section {
  width: 100%;
  max-width: 800px;
  margin: 0 auto;
  padding: 20px 0;
}

.comment-header h3 {
  font-size: 1.5rem;
  color: #333;
  margin-bottom: 10px;
}

.add-comment-form {
  margin-bottom: 30px;
}

.comment-form {
  background-color: #f9f9f9;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.login-prompt {
  margin: 20px 0;
}

.comment-loading {
  margin: 20px 0;
}

.comment-error {
  margin: 20px 0;
}

.comment-list {
  margin-top: 20px;
}

.comment-card {
  width: 100%;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
  transition: box-shadow 0.3s ease;
}

.comment-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
}

.comment-meta {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
}

.comment-avatar {
  margin-right: 10px;
  background-color: #409eff;
}

.comment-username {
  font-weight: 500;
  color: #333;
}

.comment-content {
  color: #666;
  line-height: 1.6;
  padding-top: 5px;
}

.el-timeline {
  padding-left: 16px;
}

.el-timeline-item {
  margin-bottom: 20px;
}

.el-timeline-item__timestamp {
  color: #888;
  font-size: 0.875rem;
}

.empty-comments {
  margin: 40px 0;
}

@media (max-width: 768px) {
  .comment-section {
    padding: 10px;
  }
  
  .comment-header h3 {
    font-size: 1.25rem;
  }
  
  .add-comment-form {
    margin-bottom: 20px;
  }
}
</style>
    