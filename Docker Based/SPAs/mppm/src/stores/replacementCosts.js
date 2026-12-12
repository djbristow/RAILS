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
    async updateRecalculate(id, recalculate) {
      const objectId = typeof id === "string" ? id : id?.$oid;
      if (!objectId) throw new Error("Replacement cost ID is missing");
      const res = await PpService.updateRecalculate(objectId, recalculate);
      const cost = this.replacementCosts.find((rc) =>
        (typeof rc._id === "string" ? rc._id : rc._id?.$oid) === objectId
      );
      if (cost) cost.valuation.recalculate = res.data.recalculate;
    },
    async [ADD_REPLACEMENT_COST](newReplacementCost) {
      await PpService.addReplacementCost(newReplacementCost);
      let res = await PpService.getReplacementCostById(newReplacementCost._id);
      this.replacementCosts.unshift(res.data);
    },
    async [UPDATE_REPLACEMENT_COST](id, changes) {
      const objectId = typeof id === "string" ? id : id?.$oid;
      if (!objectId) throw new Error("Replacement cost ID is missing");
      const res = await PpService.updateReplacementCost(objectId, changes);
      const index = this.replacementCosts.findIndex((rc) =>
        (typeof rc._id === "string" ? rc._id : rc._id?.$oid) === objectId
      );
      if (index !== -1) this.replacementCosts[index] = res.data;
    },
    async [DELETE_REPLACEMENT_COST](id) {
      await PpService.deleteReplacementCost(id);
      this.replacementCosts = this.replacementCosts.filter(
        (rc) => rc._id !== id
      );
    },
  },
});
