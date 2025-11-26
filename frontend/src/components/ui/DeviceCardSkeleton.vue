<template>
  <SkeletonCard
    :show-header="false"
    :show-image="true"
    image-width="100%"
    image-height="200px"
    :text-lines="[
      { width: '80%', height: '20px' },
      { width: '60%', height: '16px' },
      { width: '90%', height: '14px' },
      { width: '70%', height: '14px' }
    ]"
    :show-footer="true"
    :footer-buttons="2"
    class="device-card-skeleton"
  />
</template>

<script>
import SkeletonCard from './SkeletonCard.vue'

export default {
  name: 'DeviceCardSkeleton',
  components: {
    SkeletonCard
  }
}
</script>

<style scoped>
.device-card-skeleton {
  height: 400px;
}
</style>