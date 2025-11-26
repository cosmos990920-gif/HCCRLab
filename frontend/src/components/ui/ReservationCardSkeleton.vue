<template>
  <SkeletonCard
    :show-header="true"
    :show-actions="true"
    :show-image="false"
    :text-lines="[
      { width: '100%', height: '18px' },
      { width: '85%', height: '16px' },
      { width: '70%', height: '14px' },
      { width: '60%', height: '14px' },
      { width: '40%', height: '16px' }
    ]"
    :show-footer="true"
    :footer-buttons="3"
    class="reservation-card-skeleton"
  />
</template>

<script>
import SkeletonCard from './SkeletonCard.vue'

export default {
  name: 'ReservationCardSkeleton',
  components: {
    SkeletonCard
  }
}
</script>

<style scoped>
.reservation-card-skeleton {
  min-height: 280px;
}
</style>