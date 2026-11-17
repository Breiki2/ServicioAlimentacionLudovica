<script setup lang="ts">
import { RouterView } from 'vue-router'

import AppMensajes from '@/components/AppMensajes.vue'
import Toaster from '@/components/Toaster.vue'
</script>

<template>
  <RouterView />
  <AppMensajes />
  <Toaster />
</template>
