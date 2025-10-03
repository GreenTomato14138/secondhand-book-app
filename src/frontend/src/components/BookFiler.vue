<template>
  <el-card class="book-filter-card">
    <div slot="header" class="filter-header">
      <h3>Filter Books</h3>
    </div>

    <el-form :model="filterForm" label-width="100px" class="filter-form">
      <!-- Subject filter -->
      <el-form-item label="Subject">
        <el-select 
          v-model="filterForm.subject" 
          placeholder="All Subjects"
          clearable
          @change="handleFilterChange"
        >
          <el-option label="Computer Science" value="Computer Science" />
          <el-option label="Literature" value="Literature" />
          <el-option label="Economics" value="Economics" />
          <el-option label="History" value="History" />
          <el-option label="Others" value="Others" />
        </el-select>
      </el-form-item>

      <!-- Price range filter -->
      <el-form-item label="Price Range">
        <div class="price-range">
          <el-slider
            v-model="filterForm.priceRange"
            :min="0"
            :max="500"
            :step="10"
            range
            @change="handleFilterChange"
          />
          <div class="price-display">
            A${{ filterForm.priceRange[0] }} - A${{ filterForm.priceRange[1] }}
          </div>
        </div>
      </el-form-item>

      <!-- Sort option -->
      <el-form-item label="Sort By">
        <el-radio-group 
          v-model="filterForm.sortBy" 
          @change="handleFilterChange"
        >
          <el-radio-button label="newest">Newest</el-radio-button>
          <el-radio-button label="price_low">Price: Low to High</el-radio-button>
          <el-radio-button label="price_high">Price: High to Low</el-radio-button>
        </el-radio-group>
      </el-form-item>

      <!-- Action buttons -->
      <el-form-item class="filter-actions">
        <el-button 
          type="primary" 
          @click="applyFilters"
          :loading="isLoading"
        >
          Apply Filters
        </el-button>
        <el-button 
          @click="resetFilters"
          style="margin-left: 10px;"
        >
          Reset
        </el-button>
      </el-form-item>
    </el-form>
  </el-card>
</template>

<script setup>
import { ref, reactive, defineProps, emit, watch } from 'vue';
import { ElCard, ElForm, ElFormItem, ElSelect, ElOption, ElSlider, ElRadioGroup, ElRadioButton, ElButton } from 'element-plus';

// Define props for initial filter values
const props = defineProps({
  initialSubject: {
    type: String,
    default: ''
  },
  initialPriceRange: {
    type: Array,
    default: () => [0, 500]
  },
  initialSortBy: {
    type: String,
    default: 'newest'
  }
});

// Filter form state
const filterForm = reactive({
  subject: props.initialSubject,
  priceRange: [...props.initialPriceRange],
  sortBy: props.initialSortBy
});

// Loading state for filter application
const isLoading = ref(false);

// Emit filter changes to parent component
const emit = emit();

// Handle filter changes (debounced to prevent excessive API calls)
let filterTimeout = null;
const handleFilterChange = () => {
  // Clear previous timeout to debounce
  if (filterTimeout) clearTimeout(filterTimeout);
  
  // Delay emission to wait for user to finish input
  filterTimeout = setTimeout(() => {
    emit('filter-change', { ...filterForm });
  }, 500);
};

// Apply filters immediately
const applyFilters = () => {
  isLoading.value = true;
  emit('filter-apply', { ...filterForm });
  
  // Simulate loading state (would typically match API request duration)
  setTimeout(() => {
    isLoading.value = false;
  }, 500);
};

// Reset filters to default values
const resetFilters = () => {
  filterForm.subject = '';
  filterForm.priceRange = [0, 500];
  filterForm.sortBy = 'newest';
  
  // Emit reset immediately
  isLoading.value = true;
  emit('filter-reset', { ...filterForm });
  
  setTimeout(() => {
    isLoading.value = false;
  }, 500);
};

// Update form when initial props change (e.g., from parent)
watch([() => props.initialSubject, () => props.initialPriceRange, () => props.initialSortBy], 
  ([newSubject, newPriceRange, newSortBy]) => {
    filterForm.subject = newSubject;
    filterForm.priceRange = [...newPriceRange];
    filterForm.sortBy = newSortBy;
  }
);
</script>

<style scoped>
.book-filter-card {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  border-radius: 8px;
}

.filter-header {
  padding: 12px 20px;
  border-bottom: 1px solid #f0f0f0;
}

.filter-header h3 {
  margin: 0;
  font-size: 18px;
  color: #333;
  font-weight: 500;
}

.filter-form {
  padding: 20px;
}

.price-range {
  padding: 10px 0;
}

.price-display {
  text-align: center;
  margin-top: 10px;
  color: #666;
  font-size: 14px;
}

.filter-actions {
  margin-top: 15px;
  display: flex;
  justify-content: flex-end;
}

/* Responsive adjustments */
@media (max-width: 768px) {
  .filter-form {
    padding: 15px;
  }
  
  .filter-actions {
    flex-direction: column;
    gap: 10px;
  }
  
  .filter-actions el-button {
    width: 100%;
    margin-left: 0 !important;
  }
  
  .el-radio-group {
    display: flex;
    flex-wrap: wrap;
  }
  
  .el-radio-button {
    margin-bottom: 8px;
  }
}
</style>
    