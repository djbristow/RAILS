import { defineStore } from "pinia";
import PpService from "@/services/PpService";

export const GET_REPLACEMENT_COST_BY_ID = "GET_REPLACEMENT_COST_BY_ID";
export const GET_REPLACEMENT_COSTS = "GET_REPLACEMENT_COSTS";
export const ADD_REPLACEMENT_COST = "ADD_REPLACEMENT_COST";
export const UPDATE_REPLACEMENT_COST = "UPDATE_REPLACEMENT_COST";
export const DELETE_REPLACEMENT_COST = "DELETE_REPLACEMENT_COST";

export const useReplacementCostsStore = defineStore("replacementCosts", {
  state: () => ({
    replacementCosts: [],
  }),

  actions: {
    [GET_REPLACEMENT_COST_BY_ID](id) {
      return this.replacementCosts.find((rc) => rc._id === id);
    },
    async [GET_REPLACEMENT_COSTS]() {
      const res = await PpService.fetchReplacementCostList();
      this.replacementCosts = res.data;
    },
    async [ADD_REPLACEMENT_COST](newReplacementCost) {
      await PpService.addReplacementCost(newReplacementCost);
      let res = await PpService.getReplacementCostById(newReplacementCost._id);
      this.replacementCosts.unshift(res.data);
    },
    async [UPDATE_REPLACEMENT_COST](replacementCost) {
      await PpService.updateReplacementCost(replacementCost);
      this.replacementCosts = this.replacementCosts.filter(
        (rc) => rc._id !== replacementCost._id
      );
      this.replacementCosts.unshift(replacementCost);
    },
    async [DELETE_REPLACEMENT_COST](id) {
      await PpService.deleteReplacementCost(id);
      this.replacementCosts = this.replacementCosts.filter(
        (rc) => rc._id !== id
      );
    },
  },
});
