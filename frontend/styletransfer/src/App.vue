<template>
  <head>
    <link rel="stylesheet" href="assets">
  </head>
  <div id="app" class="min-h-screen bg-gray-500 text-center p-4">
    <div class="max-w-4xl mx-auto bg-white p-8 rounded-xl shadow-lg">
      <h1 class="text-4xl font-bold text-gray-900 mb-8">Neural Style Transfer</h1>
      <ImageProcessor />
    </div>
  </div>
</template>

<script>
import ImageProcessor from './components/ImageProcessor.vue';

export default {
  components: {
    ImageProcessor
  }
};
</script>

<style>
/* No custom styles are needed here */
</style>
