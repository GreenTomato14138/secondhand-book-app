import { createRouter, createWebHistory } from 'vue-router';
import { useUserStore } from '@/store/userStore';

// 导入页面组件
import HomeView from '@/views/HomeView.vue';
import BookDetail from '@/views/BookDetail.vue';
import BookPublish from '@/views/BookPublish.vue';
import MyCollections from '@/views/MyCollections.vue';
import LoginView from '@/views/LoginView.vue';
import RegisterView from '@/views/RegisterView.vue';
import NotFound from '@/views/NotFound.vue';

// 路由配置
const routes = [
  {
    path: '/',
    name: 'home',
    component: HomeView,
    meta: {
      title: 'Secondhand Book Marketplace',
      requiresAuth: false  // 不需要登录即可访问
    }
  },
  {
    path: '/books/:id',
    name: 'bookDetail',
    component: BookDetail,
    meta: {
      title: 'Book Details',
      requiresAuth: false  // 书籍详情公开访问
    },
    props: true  // 将URL参数作为props传递给组件
  },
  {
    path: '/publish',
    name: 'bookPublish',
    component: BookPublish,
    meta: {
      title: 'Publish New Book',
      requiresAuth: true  // 需要登录才能发布书籍
    }
  },
  {
    path: '/collections',
    name: 'myCollections',
    component: MyCollections,
    meta: {
      title: 'My Collections',
      requiresAuth: true  // 需要登录才能查看收藏
    }
  },
  {
    path: '/login',
    name: 'login',
    component: LoginView,
    meta: {
      title: 'Login',
      requiresAuth: false,
      guestOnly: true  // 仅未登录用户可访问
    }
  },
  {
    path: '/register',
    name: 'register',
    component: RegisterView,
    meta: {
      title: 'Register',
      requiresAuth: false,
      guestOnly: true  // 仅未登录用户可访问
    }
  },
  {
    path: '/:pathMatch(.*)*',  // 匹配所有未定义的路由
    name: 'notFound',
    component: NotFound,
    meta: {
      title: 'Page Not Found',
      requiresAuth: false
    }
  }
];

// 创建路由实例
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),  // 使用HTML5 history模式
  routes,
  scrollBehavior() {
    // 导航时滚动到顶部
    return { top: 0 };
  }
});

// 全局前置守卫 - 处理路由权限
router.beforeEach((to, from, next) => {
  const userStore = useUserStore();
  const isAuthenticated = userStore.isLoggedIn;

  // 设置页面标题
  document.title = to.meta.title || 'Secondhand Book App';

  // 处理需要登录的路由
  if (to.meta.requiresAuth && !isAuthenticated) {
    // 未登录访问受保护路由，重定向到登录页，并记录目标地址
    next({ name: 'login', query: { redirect: to.fullPath } });
    return;
  }

  // 处理仅游客可访问的路由（登录/注册）
  if (to.meta.guestOnly && isAuthenticated) {
    // 已登录用户访问登录/注册页，重定向到首页
    next({ name: 'home' });
    return;
  }

  // 正常访问
  next();
});

export default router;
