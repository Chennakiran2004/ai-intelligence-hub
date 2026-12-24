import { AuthStore } from './AuthStore'
import { WorkspaceStore } from './WorkspaceStore'

export class RootStore {
  auth: AuthStore
  workspace: WorkspaceStore

  constructor() {
    this.workspace = new WorkspaceStore()
    this.auth = new AuthStore(this)
  }

  loadWorkspace() { this.workspace.loadWorkspace() }
  reset() { this.workspace.reset() }
}

export const rootStore = new RootStore()
