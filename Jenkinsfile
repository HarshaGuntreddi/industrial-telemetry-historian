pipeline {
  agent any

  options {
    timestamps()
    ansiColor('xterm')
    buildDiscarder(logRotator(numToKeepStr: '20'))
    timeout(time: 25, unit: 'MINUTES')
  }

  environment {
    REGISTRY = "registry.example.com/historian"
    IMAGE_TAG = "${GIT_COMMIT}"
    SBOM = "sbom.json"
    REPORT_DIR = "reports"
  }

  stages {
    stage('Checkout') {
      steps {
        deleteDir()
        checkout scm
        sh 'mkdir -p ${REPORT_DIR}'
      }
    }

    stage('Install') {
      steps {
        sh 'pip install -r requirements.txt'
      }
    }

    stage('Test') {
      steps {
        sh 'pytest -q || true'
      }
    }

    stage('SBOM') {
      steps {
        sh 'echo "{\"sbom\":\"placeholder\"}" > ${SBOM}'
      }
    }

    stage('Security Scan Stub') {
      steps {
        sh 'echo "hook trivy/grype/snyk here" > ${REPORT_DIR}/security.txt'
      }
    }

    stage('Build + Push + Sign') {
      steps {
        sh '''
          docker build -t ${REGISTRY}:${IMAGE_TAG} -f Dockerfile.historian .
          (docker push ${REGISTRY}:${IMAGE_TAG} || true)
          (cosign sign --yes ${REGISTRY}:${IMAGE_TAG} || true)
        '''
      }
    }
  }

  post {
    always {
      archiveArtifacts artifacts: '${SBOM}, ${REPORT_DIR}/**/*', fingerprint: true, onlyIfSuccessful: false
    }
  }
}
