<template>
  <div class="test-reservation-approvals">
    <div class="page-header">
      <h1>Test: Reservation Approval List</h1>
      <p>Testing the ReservationApprovalList component</p>
    </div>

    <p>Admin approval tools have been removed.</p>
  </div>
</template>

<script>

export default {
  name: 'TestReservationApprovals',
  components: {},
  setup() {
    return {}
  }
}
</script>

<style scoped>
.test-reservation-approvals {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 32px;
}

.page-header h1 {
  font-size: 2rem;
  font-weight: 600;
  color: var(--cardiff-gray-900);
  margin-bottom: 8px;
}

.page-header p {
  color: var(--cardiff-gray-600);
  font-size: 1.1rem;
}
</style>