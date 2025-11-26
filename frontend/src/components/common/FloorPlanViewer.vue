<template>
  <div class="floor-plan-viewer">
    <div class="floor-plan-container">
      <h3>Floor Plan Viewer</h3>
      <p>Floor plan visualization will be implemented here.</p>
    </div>
  </div>
</template>

<script>
export default {
  name: 'FloorPlanViewer',
  props: {
    floorPlan: {
      type: Object,
      default: () => ({})
    }
  }
}
</script>

<style scoped>
.floor-plan-viewer {
  padding: 20px;
  border: 1px solid #ddd;
  border-radius: 8px;
}

.floor-plan-container {
  text-align: center;
}
</style>