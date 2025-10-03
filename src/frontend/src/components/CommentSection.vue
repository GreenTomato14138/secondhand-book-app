<template>
  <div class="comment-section">
    <!-- 评论区标题 -->
    <div class="comment-header">
      <h3>Comments ({{ comments.length }})</h3>
      <el-divider />
    </div>

    <!-- 评论输入框（仅登录用户可见） -->
    <div class="comment-input-container" v-if="isAuthenticated">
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
            @click="submitComment"
            :loading="isSubmitting"
          >
            Post Comment
          </el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 未登录提示 -->
    <el-alert 
      v-if="!isAuthenticated" 
      type="info" 
      title="Please log in to leave a comment" 
      show-icon 
      class="login-prompt"
    />

    <!-- 评论加载状态 -->
    <el-skeleton 
      v-if="isLoading" 
      :rows="3" 
      class="loading-skeleton"
    />

    <!-- 评论加载错误 -->
    <el-alert 
      v-if="errorMessage" 
      type="error" 
      :title="errorMessage" 
      show-icon 
      class="error-alert"
    />

    <!-- 评论列表 -->
    <div class="comments-list" v-if="!isLoading && !errorMessage">
      <el-timeline v-if="comments.length > 0">
        <el-timeline-item 
          v-for="(comment, index) in comments" 
          :key="index"
          :timestamp="formatDate(comment.createdAt)"
          placement="top"
        >
          <el-card class="comment-card">
            <div class="comment-author">
              <el-avatar :icon="User" class="author-avatar" />
              <span class="author-name">{{ comment.username }}</span>
            </div>
            <div class="comment-content">{{ comment.content }}</div>
          </el-card>
        </el-timeline-item>
      </el-timeline>

      <!-- 无评论状态 -->
      <el-empty 
        v-if="comments.length === 0" 
        description="No comments yet"
        class="empty-state"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch, defineProps, emit } from 'vue';
import { ElMessage, ElForm, ElFormItem, ElInput, ElButton, ElTimeline, ElTimelineItem, ElCard, ElAvatar, ElAlert, ElSkeleton, ElEmpty } from 'element-plus';
import { User } from '@element-plus/icons-vue';
import { getCommentsByBookId, addNewComment } from '@/api/commentApi';
import { useUserStore } from '@/store/userStore';

// 接收父组件传递的书籍ID
const props = defineProps({
  bookId: {
    type: String,
    required: true,
    description: 'The ID of the book to load comments for'
  }
});

// 状态管理
const userStore = useUserStore();
const isAuthenticated = ref(userStore.isLoggedIn);

// 评论数据
const comments = ref([]);
const isLoading = ref(false);
const errorMessage = ref('');
const isSubmitting = ref(false);

// 评论表单
const commentForm = reactive({
  content: ''
});

// 表单验证规则
const commentRules = reactive({
  content: [
    { required: true, message: 'Please enter your comment', trigger: 'blur' },
    { max: 1000, message: 'Comment cannot exceed 1000 characters', trigger: 'blur' }
  ]
});

// 格式化日期
const formatDate = (timestamp) => {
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

// 获取评论列表
const fetchComments = async () => {
  try {
    isLoading.value = true;
    errorMessage.value = '';
    const response = await getCommentsByBookId(props.bookId);
    comments.value = response.data;
  } catch (error) {
    errorMessage.value = 'Failed to load comments: ' + (error.message || 'Unknown error');
    console.error('Error fetching comments:', error);
  } finally {
    isLoading.value = false;
  }
};

// 提交评论
const submitComment = async () => {
  if (!isAuthenticated.value) {
    ElMessage.warning('Please log in to post comments');
    return;
  }

  try {
    // 验证表单
    const formRef = ref(null);
    await formRef.value.validate();
    
    isSubmitting.value = true;
    const newComment = await addNewComment(props.bookId, {
      content: commentForm.content
    });
    
    // 添加新评论到列表头部
    comments.value.unshift(newComment.data);
    commentForm.content = ''; // 清空输入框
    ElMessage.success('Comment posted successfully');
  } catch (error) {
    if (error.name !== 'ValidationError') {
      ElMessage.error('Failed to post comment: ' + (error.message || 'Unknown error'));
    }
  } finally {
    isSubmitting.value = false;
  }
};

// 初始化加载评论
onMounted(() => {
  fetchComments();
});

// 监听书籍ID变化，重新加载评论
watch(() => props.bookId, () => {
  fetchComments();
});

// 监听用户登录状态变化
watch(() => userStore.isLoggedIn, (newVal) => {
  isAuthenticated.value = newVal;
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
  margin: 0 0 10px 0;
  font-size: 1.5rem;
  color: #333;
}

.comment-input-container {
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

.loading-skeleton {
  margin: 20px 0;
}

.error-alert {
  margin: 20px 0;
}

.comments-list {
  margin-top: 20px;
}

.comment-card {
  width: 100%;
  margin-bottom: 15px;
  transition: all 0.3s ease;
}

.comment-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.comment-author {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
}

.author-avatar {
  margin-right: 10px;
  background-color: #409eff;
}

.author-name {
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

.el-timeline-item__timestamp {
  color: #888;
  font-size: 0.875rem;
}

.empty-state {
  margin: 40px 0;
}

@media (max-width: 768px) {
  .comment-section {
    padding: 10px;
  }
  
  .comment-form {
    padding: 15px;
  }
  
  .el-timeline-item {
    margin-bottom: 20px;
  }
}
</style>
    