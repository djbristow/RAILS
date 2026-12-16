<template>
  <v-card width="400">
    <v-card-title class="headline">Delete Replacement Cost</v-card-title>
    <v-card-text>
      <p>
        Are you sure you want to delete this replacement cost record?
      </p>
      <p v-if="replacementCost">
        <strong>Rolling Stock:</strong> {{ replacementCost.rollingStock || "Not available" }}
      </p>
    </v-card-text>
    <v-card-actions>
      <v-spacer></v-spacer>
      <v-btn
        @click="$emit('closeDeleteDialog')"
        color="blue darken-1"
        text
      >
        Cancel
      </v-btn>
      <v-btn @click="deleteReplacementCost" color="red darken-1" text>
        Delete
      </v-btn>
    </v-card-actions>
  </v-card>
</template>

<script setup>
import { useReplacementCostsStore } from "@/stores/replacementCosts";

const props = defineProps({
  replacementCost: Object,
});

const emit = defineEmits(["closeDeleteDialog"]);
const replacementCostsStore = useReplacementCostsStore();

const deleteReplacementCost = async () => {
  await replacementCostsStore.DELETE_REPLACEMENT_COST(props.replacementCost._id);
  emit("closeDeleteDialog");
};
</script>
