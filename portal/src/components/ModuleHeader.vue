<script setup lang="ts">
withDefaults(defineProps<{
  titleId?: string
  eyebrow?: string
  description?: string
}>(), {
  titleId: undefined,
  eyebrow: undefined,
  description: undefined,
})
</script>

<template>
  <header class="module-header">
    <div class="module-header__copy">
      <p v-if="eyebrow" class="module-header__eyebrow">{{ eyebrow }}</p>
      <h1 :id="titleId"><slot name="title" /></h1>
      <p v-if="description" class="module-header__description">{{ description }}</p>
    </div>
    <div v-if="$slots.actions" class="module-header__actions">
      <slot name="actions" />
    </div>
  </header>
</template>

<style scoped>
.module-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--color-plata);
}

.module-header__eyebrow {
  margin: 0;
  color: var(--color-musgo-gris);
  font-size: var(--text-caption);
  font-weight: 700;
  letter-spacing: .08em;
  text-transform: uppercase;
}

.module-header h1 { margin-top: 6px; font-size: var(--text-heading-lg); }
.module-header :slotted(.destacado) { color: var(--color-ludovica); font-style: normal; }
.module-header__description { margin: 8px 0 0; color: var(--color-musgo-gris); font-size: var(--text-body-sm); }
.module-header__actions { display: flex; flex-wrap: wrap; gap: 10px; }

@media (max-width: 767px) {
  .module-header { align-items: stretch; flex-direction: column; }
  .module-header__actions { width: 100%; }
  .module-header__actions > * { flex: 1 1 auto; }
}
</style>
