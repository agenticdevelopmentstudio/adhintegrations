import { integrationTsup } from '../tsup.preset'

export default integrationTsup(['src/index.ts', 'src/parse-path.ts', 'src/IntegrationsOAuthCallback.tsx'])
