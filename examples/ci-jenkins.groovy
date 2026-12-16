pipeline {
  agent any
  stages {
    stage('SchemaDiff') {
      steps { sh 'pip install -e . pytest && pytest -q' }
    }
  }
}
