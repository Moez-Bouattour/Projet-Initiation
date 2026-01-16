/** @odoo-module */

import { ListController } from "@web/views/list/list_controller";
import { registry } from "@web/core/registry";
import { listView } from "@web/views/list/list_view";

export class employeeOWLListController extends ListController {
    setup() {
        super.setup();
    }

    onImportEmployees() {
        this.actionService.doAction({
            type: 'ir.actions.client',
            tag: 'import',
            params: {
                model: 'hr.employee',
            },
        });
    }
}

const viewRegistry = registry.category("views");

export const employeeListController = {
    ...listView,
    Controller: employeeOWLListController,
};

viewRegistry.add("employeeListController", employeeListController);
