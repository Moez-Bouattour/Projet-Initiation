/** @odoo-module */

import { registry } from "@web/core/registry";
import { KanbanController } from "@web/views/kanban/kanban_controller";
import { kanbanView } from "@web/views/kanban/kanban_view";

export class employeeOWLKanbanButtons extends KanbanController {
    setup() {
        super.setup();
    }

    importEmployeeKanban() {
        this.actionService.doAction({
            type: 'ir.actions.client',
            tag: 'import',
            params: {
                model: 'hr.employee',
            },
        });
    }
}
export const employeeKanbanController = {
    ...kanbanView,
    Controller: employeeOWLKanbanButtons,
};

registry.category("views").add("hr.employee.kanban.buttons", employeeKanbanController);
