<template>
  <div class="new-computer-rental">
    <!-- Page Header -->
    <div class="page-header">
      <h1 class="page-title">New Computer Rental</h1>
      <p class="page-subtitle">Request a computer rental for your research or academic work.</p>
    </div>

    <!-- Rental Form -->
    <div class="form-section">
      <BaseCard class="rental-form-card">
        <ComputerRentalForm
          @rental-created="onRentalCreated"
          @form-cancelled="onFormCancelled"
        />
      </BaseCard>
    </div>
  </div>
</template>

<script>
import { useRouter } from 'vue-router'
import { useToast } from '@/composables/useToast'
import BaseCard from '@/components/ui/BaseCard.vue'
import ComputerRentalForm from '@/components/rentals/ComputerRentalForm.vue'

export default {
  name: 'NewComputerRental',
  components: {
    BaseCard,
    ComputerRentalForm
  },
  setup() {
    const router = useRouter()
    const { showToast } = useToast()

    const onRentalCreated = (rental) => {
      showToast('Computer rental request submitted successfully!', 'success')
      // Redirect to My Bookings page to see the new rental
      router.push('/my-reservations')
    }

    const onFormCancelled = () => {
      // Go back to previous page or My Bookings
      router.push('/my-reservations')
    }

    return {
      onRentalCreated,
      onFormCancelled
    }
  }
}
</script>

<style scoped>
.new-computer-rental {
  width: 100%;
  max-width: 800px;
  margin: 0 auto;
  padding: var(--space-6);
}

/* Page Header */
.page-header {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  margin-bottom: 2rem;
  text-align: center;
}

.page-title {
  font-size: var(--text-3xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  font-family: var(--font-family-heading);
}

.page-subtitle {
  font-size: var(--text-lg);
  color: var(--text-secondary);
  margin: 0;
  line-height: 1.6;
}

/* Form Section */
.form-section {
  margin-bottom: var(--space-8);
}

.rental-form-card {
  padding: var(--space-6);
}

/* Responsive Design */
@media (max-width: 768px) {
  .new-computer-rental {
    padding: var(--space-4);
  }
  
  .page-title {
    font-size: var(--text-2xl);
  }
  
  .page-subtitle {
    font-size: var(--text-base);
  }
  
  .rental-form-card {
    padding: var(--space-4);
  }
}
</style>