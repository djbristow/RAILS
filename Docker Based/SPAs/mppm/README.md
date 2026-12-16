# mppm

David Bristow, 2019-2026

## Version
v4.4.1 2026-12-16

**M**odel **P**roject and **P**urchase **M**anager is a MEVN application that provides a user with a web application to display, create and update information of the projects and purchased items. Additionally MPPM creates PDF reports of projects and purchases.

This web application uses port 8080 natively but mapped to 3008 in a docker container.

## License

    The code in this repository is licensed under the Apache License, Version 2.0 (the "License");
    you may not use this file except in compliance with the License.
    You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

    Unless required by applicable law or agreed to in writing, software
    distributed under the License is distributed on an "AS IS" BASIS,
    WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
    See the License for the specific language governing permissions and
    limitations under the License.

**NOTE**: This software depends on other packages that may be licensed under different open source licenses.

## Component dependencies

* PPDS - Project and Purchase Data Services running on port 3007

## Admin export

The Replacement Costs CSV export includes the complete records, their object
IDs, purchase numbers, and road names and numbers. Nested fields are encoded as
separate CSV columns such as `valuation.recalculate`. Replacement Costs export
is not an import format.

The Admin report selector also offers a Replacement Costs PDF, including
rolling stock, purchase number (when available), valuation details, total cost,
and report date.

## Vue 3 + Vite

The template uses Vue 3 `<script setup>` SFCs, check out the [script setup docs](https://v3.vuejs.org/api/sfc-script-setup.html#sfc-script-setup) to learn more.

## Recommended IDE Setup

* [VS Code](https://code.visualstudio.com/) + [Volar](https://marketplace.visualstudio.com/items?itemName=Vue.volar)

## Environment Variables

* export VITE_MYPPDS_URI='127.0.0.1:3007'

* npm run dev
